from datetime import timedelta

from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView

from apps.common.responses import api_success
from apps.habits.models import Habit, HabitCheckin, HabitStatus
from apps.habits.serializers import HabitCheckinPatchSerializer, HabitCheckinSerializer, HabitSerializer


def required_date(value, name):
    parsed = parse_date(value or "")
    if parsed is None:
        raise ValidationError(f"{name} must be a valid date")
    return parsed


def required_query_date(request, name):
    return required_date(request.query_params.get(name), name)


def active_habits_for(user):
    return Habit.objects.filter(user=user, status=HabitStatus.ACTIVE).order_by("sort_order", "created_at")


class HabitListCreateView(APIView):
    def get(self, request):
        habits = active_habits_for(request.user)
        return api_success(HabitSerializer(habits, many=True).data)

    def post(self, request):
        serializer = HabitSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        habit = serializer.save(user=request.user)
        return api_success(HabitSerializer(habit).data)


class HabitDetailView(APIView):
    def get_habit(self, request, pk):
        return get_object_or_404(Habit, pk=pk, user=request.user)

    def put(self, request, pk):
        habit = self.get_habit(request, pk)
        serializer = HabitSerializer(habit, data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_success(HabitSerializer(habit).data)

    def delete(self, request, pk):
        habit = self.get_habit(request, pk)
        habit.status = HabitStatus.ARCHIVED
        habit.save(update_fields=["status", "updated_at"])
        return api_success(None, message="archived")


class HabitCheckinView(APIView):
    def patch(self, request, pk, date_value):
        habit = get_object_or_404(Habit, pk=pk, user=request.user, status=HabitStatus.ACTIVE)
        checkin_date = required_date(date_value, "date")
        serializer = HabitCheckinPatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        checkin, _ = HabitCheckin.objects.update_or_create(
            user=request.user,
            habit=habit,
            date=checkin_date,
            defaults={
                "completed": serializer.validated_data["completed"],
                "note": serializer.validated_data.get("note"),
            },
        )
        return api_success(HabitCheckinSerializer(checkin).data)


class HabitTodayView(APIView):
    def get(self, request):
        target_date = required_query_date(request, "date")
        habits = list(active_habits_for(request.user))
        checkins = {
            checkin.habit_id: checkin
            for checkin in HabitCheckin.objects.filter(user=request.user, habit__in=habits, date=target_date)
        }
        items = []
        for habit in habits:
            checkin = checkins.get(habit.id)
            items.append(
                {
                    **HabitSerializer(habit).data,
                    "checkin": serialize_checkin_state(habit, checkin, target_date),
                    "streak": streak_for(request.user, habit, target_date),
                }
            )
        return api_success({"date": target_date.isoformat(), "items": items})


class HabitContributionsView(APIView):
    def get(self, request):
        start_date = required_query_date(request, "startDate")
        end_date = required_query_date(request, "endDate")
        if start_date > end_date:
            raise ValidationError("startDate must not be after endDate")

        habits = list(active_habits_for(request.user))
        checkins = HabitCheckin.objects.filter(
            user=request.user,
            habit__in=habits,
            date__gte=start_date,
            date__lte=end_date,
        )
        completed_by_date = {}
        for checkin in checkins:
            if checkin.completed:
                completed_by_date[checkin.date] = completed_by_date.get(checkin.date, 0) + 1

        days = []
        current = start_date
        while current <= end_date:
            completed_count = completed_by_date.get(current, 0)
            total_count = len(habits)
            days.append(
                {
                    "date": current.isoformat(),
                    "completedCount": completed_count,
                    "totalCount": total_count,
                    "completionRate": 0 if total_count == 0 else completed_count / total_count,
                }
            )
            current += timedelta(days=1)

        summary = {
            "totalDays": len(days),
            "completedDays": len([day for day in days if day["completedCount"] > 0]),
            "totalHabits": len(habits),
        }
        return api_success({"summary": summary, "days": days})


def serialize_checkin_state(habit, checkin, target_date):
    if checkin is None:
        return {
            "habitId": habit.id,
            "date": target_date.isoformat(),
            "completed": False,
            "note": None,
            "updatedAt": None,
        }
    return HabitCheckinSerializer(checkin).data


def streak_for(user, habit, target_date):
    streak = 0
    cursor = target_date
    today_checkin = HabitCheckin.objects.filter(user=user, habit=habit, date=target_date, completed=True).exists()
    if not today_checkin:
        cursor -= timedelta(days=1)
    while HabitCheckin.objects.filter(user=user, habit=habit, date=cursor, completed=True).exists():
        streak += 1
        cursor -= timedelta(days=1)
    return streak

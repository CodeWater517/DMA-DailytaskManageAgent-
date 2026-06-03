from datetime import timedelta

from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView

from apps.common.responses import api_success
from apps.tasks.models import DailyTask
from apps.tasks.serializers import DailyTaskSerializer, TaskCompletionSerializer


def required_date_param(request, name):
    value = request.query_params.get(name)
    parsed = parse_date(value or "")
    if parsed is None:
        raise ValidationError(f"{name} must be a valid date")
    return parsed


class DailyTaskListCreateView(APIView):
    def get(self, request):
        task_date = required_date_param(request, "date")
        tasks = DailyTask.objects.filter(user=request.user, task_date=task_date).order_by("created_at")
        return api_success(DailyTaskSerializer(tasks, many=True).data)

    def post(self, request):
        serializer = DailyTaskSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        task = serializer.save(user=request.user, completed=False)
        return api_success(DailyTaskSerializer(task).data)


class TaskSummaryView(APIView):
    def get(self, request):
        start_date = required_date_param(request, "startDate")
        end_date = required_date_param(request, "endDate")
        if start_date > end_date:
            raise ValidationError("startDate must not be after endDate")

        tasks = DailyTask.objects.filter(
            user=request.user,
            task_date__gte=start_date,
            task_date__lte=end_date,
        )
        tasks_by_date = {}
        for task in tasks:
            tasks_by_date.setdefault(task.task_date, []).append(task)

        summaries = []
        current = start_date
        while current <= end_date:
            day_tasks = tasks_by_date.get(current, [])
            total = len(day_tasks)
            completed = sum(1 for task in day_tasks if task.completed)
            summaries.append(
                {
                    "date": current.isoformat(),
                    "totalTasks": total,
                    "completedTasks": completed,
                    "completionRate": 0 if total == 0 else completed / total,
                }
            )
            current += timedelta(days=1)
        return api_success(summaries)


class DailyTaskDetailView(APIView):
    def get_task(self, request, pk):
        return get_object_or_404(DailyTask, pk=pk, user=request.user)

    def put(self, request, pk):
        task = self.get_task(request, pk)
        serializer = DailyTaskSerializer(task, data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_success(DailyTaskSerializer(task).data)

    def delete(self, request, pk):
        task = self.get_task(request, pk)
        task.delete()
        return api_success(None, message="deleted")


class TaskCompletionView(APIView):
    def patch(self, request, pk):
        task = get_object_or_404(DailyTask, pk=pk, user=request.user)
        serializer = TaskCompletionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        completed = serializer.validated_data["completed"]
        task.completed = completed
        task.completed_at = timezone.now() if completed else None
        task.save(update_fields=["completed", "completed_at", "updated_at"])
        return api_success(DailyTaskSerializer(task).data)

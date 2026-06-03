from django.shortcuts import get_object_or_404
from rest_framework.views import APIView

from apps.common.responses import api_success
from apps.goals.models import LongTermGoal, MidTermGoal
from apps.goals.serializers import LongTermGoalSerializer, MidTermGoalSerializer


class LongTermGoalListCreateView(APIView):
    def get(self, request):
        goals = LongTermGoal.objects.filter(user=request.user).order_by("-updated_at")
        return api_success(LongTermGoalSerializer(goals, many=True).data)

    def post(self, request):
        serializer = LongTermGoalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        goal = serializer.save(user=request.user)
        return api_success(LongTermGoalSerializer(goal).data)


class LongTermGoalDetailView(APIView):
    def get_goal(self, request, pk):
        return get_object_or_404(LongTermGoal, pk=pk, user=request.user)

    def put(self, request, pk):
        goal = self.get_goal(request, pk)
        serializer = LongTermGoalSerializer(goal, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_success(LongTermGoalSerializer(goal).data)

    def delete(self, request, pk):
        goal = self.get_goal(request, pk)
        goal.delete()
        return api_success(None, message="deleted")


class MidTermGoalListCreateView(APIView):
    def get(self, request):
        goals = MidTermGoal.objects.filter(user=request.user).order_by("-updated_at")
        return api_success(MidTermGoalSerializer(goals, many=True).data)

    def post(self, request):
        serializer = MidTermGoalSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        goal = serializer.save(user=request.user)
        return api_success(MidTermGoalSerializer(goal).data)


class MidTermGoalDetailView(APIView):
    def get_goal(self, request, pk):
        return get_object_or_404(MidTermGoal, pk=pk, user=request.user)

    def put(self, request, pk):
        goal = self.get_goal(request, pk)
        serializer = MidTermGoalSerializer(goal, data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return api_success(MidTermGoalSerializer(goal).data)

    def delete(self, request, pk):
        goal = self.get_goal(request, pk)
        goal.delete()
        return api_success(None, message="deleted")

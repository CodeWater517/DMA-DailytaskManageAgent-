from rest_framework.views import APIView

from apps.common.responses import api_success
from apps.planner.serializers import AdoptSuggestionsSerializer, PlannerSuggestionRequestSerializer
from apps.planner.services import PlannerService
from apps.tasks.serializers import DailyTaskSerializer


class PlannerSuggestionsView(APIView):
    def post(self, request):
        serializer = PlannerSuggestionRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = PlannerService().generate(request.user, serializer.validated_data["plan_date"])
        return api_success(plan)


class AdoptSuggestionsView(APIView):
    def post(self, request):
        serializer = AdoptSuggestionsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tasks = PlannerService().adopt(
            request.user,
            serializer.validated_data["plan_date"],
            serializer.validated_data["suggestions"],
        )
        return api_success(DailyTaskSerializer(tasks, many=True).data)

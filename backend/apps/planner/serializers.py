from rest_framework import serializers

from apps.common.serializers import NullableTrimmedCharField, blank_to_none
from apps.tasks.models import TaskPriority


class PlannerSuggestionRequestSerializer(serializers.Serializer):
    planDate = serializers.DateField(source="plan_date")


class PlannerSuggestionSerializer(serializers.Serializer):
    midTermGoalId = serializers.IntegerField(required=False, allow_null=True)
    title = serializers.CharField(max_length=200)
    description = NullableTrimmedCharField(
        max_length=2000,
        allow_blank=True,
        allow_null=True,
        required=False,
    )
    priority = serializers.ChoiceField(
        choices=TaskPriority.choices,
        required=False,
        default=TaskPriority.MEDIUM,
    )

    def validate_title(self, value):
        return value.strip()

    def validate_description(self, value):
        return blank_to_none(value)


class AdoptSuggestionsSerializer(serializers.Serializer):
    planDate = serializers.DateField(source="plan_date")
    suggestions = PlannerSuggestionSerializer(many=True, allow_empty=False)

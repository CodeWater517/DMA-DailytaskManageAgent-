from rest_framework import serializers

from apps.common.serializers import NullableTrimmedCharField, blank_to_none
from apps.goals.models import GoalStatus, LongTermGoal, MidTermGoal


class LongTermGoalSerializer(serializers.ModelSerializer):
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    description = NullableTrimmedCharField(
        max_length=2000,
        allow_blank=True,
        allow_null=True,
        required=False,
    )
    status = serializers.ChoiceField(choices=GoalStatus.choices, required=False, default=GoalStatus.ACTIVE)

    class Meta:
        model = LongTermGoal
        fields = ("id", "title", "description", "status", "createdAt", "updatedAt")

    def validate_title(self, value):
        return value.strip()

    def validate_description(self, value):
        return blank_to_none(value)


class MidTermGoalSerializer(serializers.ModelSerializer):
    longTermGoalId = serializers.PrimaryKeyRelatedField(
        source="long_term_goal",
        allow_null=True,
        required=False,
        queryset=LongTermGoal.objects.none(),
    )
    startDate = serializers.DateField(source="start_date", allow_null=True, required=False)
    targetDate = serializers.DateField(source="target_date", allow_null=True, required=False)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    description = NullableTrimmedCharField(
        max_length=2000,
        allow_blank=True,
        allow_null=True,
        required=False,
    )
    status = serializers.ChoiceField(choices=GoalStatus.choices, required=False, default=GoalStatus.ACTIVE)

    class Meta:
        model = MidTermGoal
        fields = (
            "id",
            "longTermGoalId",
            "title",
            "description",
            "status",
            "startDate",
            "targetDate",
            "createdAt",
            "updatedAt",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            self.fields["longTermGoalId"].queryset = LongTermGoal.objects.filter(user=request.user)

    def validate_title(self, value):
        return value.strip()

    def validate_description(self, value):
        return blank_to_none(value)

    def validate(self, attrs):
        start_date = attrs.get("start_date")
        target_date = attrs.get("target_date")
        if start_date and target_date and start_date > target_date:
            raise serializers.ValidationError("startDate must not be after targetDate")
        return attrs

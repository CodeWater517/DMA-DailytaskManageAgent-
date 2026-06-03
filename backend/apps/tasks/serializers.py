from rest_framework import serializers

from apps.common.serializers import NullableTrimmedCharField, blank_to_none
from apps.goals.models import MidTermGoal
from apps.tasks.models import DailyTask, TaskPriority


class DailyTaskSerializer(serializers.ModelSerializer):
    midTermGoalId = serializers.PrimaryKeyRelatedField(
        source="mid_term_goal",
        allow_null=True,
        required=False,
        queryset=MidTermGoal.objects.none(),
    )
    taskDate = serializers.DateField(source="task_date")
    completedAt = serializers.DateTimeField(source="completed_at", read_only=True)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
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
    completed = serializers.BooleanField(read_only=True)

    class Meta:
        model = DailyTask
        fields = (
            "id",
            "midTermGoalId",
            "taskDate",
            "title",
            "description",
            "priority",
            "completed",
            "completedAt",
            "createdAt",
            "updatedAt",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            self.fields["midTermGoalId"].queryset = MidTermGoal.objects.filter(user=request.user)

    def validate_title(self, value):
        return value.strip()

    def validate_description(self, value):
        return blank_to_none(value)


class TaskCompletionSerializer(serializers.Serializer):
    completed = serializers.BooleanField()


class DailyCompletionSummarySerializer(serializers.Serializer):
    date = serializers.DateField()
    totalTasks = serializers.IntegerField()
    completedTasks = serializers.IntegerField()
    completionRate = serializers.FloatField()

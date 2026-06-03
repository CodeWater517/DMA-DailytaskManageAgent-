from rest_framework import serializers

from apps.common.serializers import NullableTrimmedCharField, blank_to_none
from apps.goals.models import MidTermGoal
from apps.habits.models import Habit, HabitCheckin, HabitStatus


class HabitSerializer(serializers.ModelSerializer):
    midTermGoalId = serializers.PrimaryKeyRelatedField(
        source="mid_term_goal",
        allow_null=True,
        required=False,
        queryset=MidTermGoal.objects.none(),
    )
    sortOrder = serializers.IntegerField(source="sort_order", required=False, default=0)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    description = NullableTrimmedCharField(max_length=2000, allow_blank=True, allow_null=True, required=False)
    status = serializers.ChoiceField(choices=HabitStatus.choices, required=False, default=HabitStatus.ACTIVE)
    color = serializers.CharField(max_length=24, required=False, default="#2f80ed")

    class Meta:
        model = Habit
        fields = (
            "id",
            "title",
            "description",
            "status",
            "color",
            "sortOrder",
            "midTermGoalId",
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


class HabitCheckinSerializer(serializers.ModelSerializer):
    habitId = serializers.IntegerField(source="habit_id", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    note = NullableTrimmedCharField(max_length=2000, allow_blank=True, allow_null=True, required=False)

    class Meta:
        model = HabitCheckin
        fields = ("habitId", "date", "completed", "note", "updatedAt")
        read_only_fields = ("habitId", "date", "updatedAt")

    def validate_note(self, value):
        return blank_to_none(value)


class HabitCheckinPatchSerializer(serializers.Serializer):
    completed = serializers.BooleanField()
    note = NullableTrimmedCharField(max_length=2000, allow_blank=True, allow_null=True, required=False)

    def validate_note(self, value):
        return blank_to_none(value)

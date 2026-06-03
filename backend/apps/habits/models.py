from django.conf import settings
from django.db import models

from apps.goals.models import MidTermGoal


class HabitStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    ARCHIVED = "ARCHIVED", "Archived"


class Habit(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
    )
    mid_term_goal = models.ForeignKey(
        MidTermGoal,
        on_delete=models.SET_NULL,
        related_name="habits",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=160)
    description = models.TextField(max_length=2000, null=True, blank=True)
    status = models.CharField(max_length=32, choices=HabitStatus.choices, default=HabitStatus.ACTIVE)
    color = models.CharField(max_length=24, default="#2f80ed")
    sort_order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "habits"

    def __str__(self):
        return self.title


class HabitCheckin(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habit_checkins",
    )
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="checkins")
    date = models.DateField()
    completed = models.BooleanField(default=False)
    note = models.TextField(max_length=2000, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "habit_checkins"
        constraints = [
            models.UniqueConstraint(fields=("user", "habit", "date"), name="unique_user_habit_checkin_date")
        ]

    def __str__(self):
        return f"{self.habit.title} @ {self.date}"

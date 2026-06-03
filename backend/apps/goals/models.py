from django.conf import settings
from django.db import models


class GoalStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    ARCHIVED = "ARCHIVED", "Archived"


class LongTermGoal(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="long_term_goals",
    )
    title = models.CharField(max_length=160)
    description = models.TextField(max_length=2000, null=True, blank=True)
    status = models.CharField(max_length=32, choices=GoalStatus.choices, default=GoalStatus.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "long_term_goals"

    def __str__(self):
        return self.title


class MidTermGoal(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mid_term_goals",
    )
    long_term_goal = models.ForeignKey(
        LongTermGoal,
        on_delete=models.SET_NULL,
        related_name="mid_term_goals",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=160)
    description = models.TextField(max_length=2000, null=True, blank=True)
    status = models.CharField(max_length=32, choices=GoalStatus.choices, default=GoalStatus.ACTIVE)
    start_date = models.DateField(null=True, blank=True)
    target_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "mid_term_goals"

    def __str__(self):
        return self.title

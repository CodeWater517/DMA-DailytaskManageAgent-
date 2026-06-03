from django.conf import settings
from django.db import models

from apps.goals.models import MidTermGoal


class TaskPriority(models.TextChoices):
    LOW = "LOW", "Low"
    MEDIUM = "MEDIUM", "Medium"
    HIGH = "HIGH", "High"


class DailyTask(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="daily_tasks",
    )
    mid_term_goal = models.ForeignKey(
        MidTermGoal,
        on_delete=models.SET_NULL,
        related_name="daily_tasks",
        null=True,
        blank=True,
    )
    task_date = models.DateField()
    title = models.CharField(max_length=200)
    description = models.TextField(max_length=2000, null=True, blank=True)
    priority = models.CharField(max_length=32, choices=TaskPriority.choices, default=TaskPriority.MEDIUM)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "daily_tasks"

    def __str__(self):
        return self.title

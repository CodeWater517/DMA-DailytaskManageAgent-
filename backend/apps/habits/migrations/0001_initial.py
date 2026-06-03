from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("goals", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Habit",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160)),
                ("description", models.TextField(blank=True, max_length=2000, null=True)),
                ("status", models.CharField(choices=[("ACTIVE", "Active"), ("ARCHIVED", "Archived")], default="ACTIVE", max_length=32)),
                ("color", models.CharField(default="#2f80ed", max_length=24)),
                ("sort_order", models.IntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("mid_term_goal", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="habits", to="goals.midtermgoal")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="habits", to=settings.AUTH_USER_MODEL)),
            ],
            options={"db_table": "habits"},
        ),
        migrations.CreateModel(
            name="HabitCheckin",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField()),
                ("completed", models.BooleanField(default=False)),
                ("note", models.TextField(blank=True, max_length=2000, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("habit", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="checkins", to="habits.habit")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="habit_checkins", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "db_table": "habit_checkins",
                "constraints": [
                    models.UniqueConstraint(fields=("user", "habit", "date"), name="unique_user_habit_checkin_date"),
                ],
            },
        ),
    ]

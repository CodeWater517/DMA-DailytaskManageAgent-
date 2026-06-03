from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ImportJob",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("folder_path", models.TextField()),
                ("status", models.CharField(choices=[("DRAFT", "Draft"), ("APPLIED", "Applied"), ("FAILED", "Failed")], default="DRAFT", max_length=32)),
                ("draft", models.JSONField(default=dict)),
                ("warnings", models.JSONField(default=list)),
                ("source_files", models.JSONField(default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("applied_at", models.DateTimeField(blank=True, null=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="import_jobs", to=settings.AUTH_USER_MODEL)),
            ],
            options={"db_table": "import_jobs"},
        ),
    ]

from django.conf import settings
from django.db import models


class ImportJobStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    APPLIED = "APPLIED", "Applied"
    FAILED = "FAILED", "Failed"


class ImportJob(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="import_jobs",
    )
    folder_path = models.TextField()
    status = models.CharField(max_length=32, choices=ImportJobStatus.choices, default=ImportJobStatus.DRAFT)
    draft = models.JSONField(default=dict)
    warnings = models.JSONField(default=list)
    source_files = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    applied_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "import_jobs"

    def __str__(self):
        return f"{self.user_id}: {self.folder_path}"

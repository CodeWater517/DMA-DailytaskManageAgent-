from rest_framework import serializers

from apps.imports.models import ImportJob


class FolderImportRequestSerializer(serializers.Serializer):
    folderPath = serializers.CharField(source="folder_path")


class ImportJobSerializer(serializers.ModelSerializer):
    folderPath = serializers.CharField(source="folder_path", read_only=True)
    sourceFiles = serializers.JSONField(source="source_files", read_only=True)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    appliedAt = serializers.DateTimeField(source="applied_at", read_only=True)

    class Meta:
        model = ImportJob
        fields = (
            "id",
            "folderPath",
            "status",
            "draft",
            "warnings",
            "sourceFiles",
            "createdAt",
            "updatedAt",
            "appliedAt",
        )


class ImportApplySerializer(serializers.Serializer):
    longTermGoals = serializers.ListField(child=serializers.IntegerField(min_value=0), required=False)
    midTermGoals = serializers.ListField(child=serializers.IntegerField(min_value=0), required=False)
    dailyTasks = serializers.ListField(child=serializers.IntegerField(min_value=0), required=False)
    habitCheckins = serializers.ListField(child=serializers.IntegerField(min_value=0), required=False)

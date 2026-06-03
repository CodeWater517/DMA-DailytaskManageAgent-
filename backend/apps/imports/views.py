from django.shortcuts import get_object_or_404
from rest_framework.views import APIView

from apps.common.responses import api_success
from apps.imports.models import ImportJob
from apps.imports.serializers import FolderImportRequestSerializer, ImportApplySerializer, ImportJobSerializer
from apps.imports.services import apply_import_job, create_import_job


class FolderImportView(APIView):
    def post(self, request):
        serializer = FolderImportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        job = create_import_job(request.user, serializer.validated_data["folder_path"])
        return api_success(ImportJobSerializer(job).data)


class ImportDetailView(APIView):
    def get(self, request, pk):
        job = get_object_or_404(ImportJob, pk=pk, user=request.user)
        return api_success(ImportJobSerializer(job).data)


class ImportApplyView(APIView):
    def post(self, request, pk):
        job = get_object_or_404(ImportJob, pk=pk, user=request.user)
        serializer = ImportApplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        created = apply_import_job(request.user, job, serializer.validated_data)
        return api_success({"created": created, "job": ImportJobSerializer(job).data})

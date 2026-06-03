from django.urls import path

from apps.imports.views import FolderImportView, ImportApplyView, ImportDetailView


urlpatterns = [
    path("folder", FolderImportView.as_view()),
    path("<int:pk>", ImportDetailView.as_view()),
    path("<int:pk>/apply", ImportApplyView.as_view()),
]

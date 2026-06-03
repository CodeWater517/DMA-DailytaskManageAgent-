from django.urls import path

from apps.tasks.views import DailyTaskDetailView, DailyTaskListCreateView, TaskCompletionView, TaskSummaryView


urlpatterns = [
    path("tasks", DailyTaskListCreateView.as_view()),
    path("tasks/summary", TaskSummaryView.as_view()),
    path("tasks/<int:pk>", DailyTaskDetailView.as_view()),
    path("tasks/<int:pk>/completion", TaskCompletionView.as_view()),
]

from django.urls import path

from apps.habits.views import (
    HabitCheckinView,
    HabitContributionsView,
    HabitDetailView,
    HabitListCreateView,
    HabitTodayView,
)


urlpatterns = [
    path("habits", HabitListCreateView.as_view()),
    path("habits/today", HabitTodayView.as_view()),
    path("habits/contributions", HabitContributionsView.as_view()),
    path("habits/<int:pk>", HabitDetailView.as_view()),
    path("habits/<int:pk>/checkins/<str:date_value>", HabitCheckinView.as_view()),
]

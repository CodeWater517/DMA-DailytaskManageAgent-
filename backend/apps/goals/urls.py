from django.urls import path

from apps.goals.views import (
    LongTermGoalDetailView,
    LongTermGoalListCreateView,
    MidTermGoalDetailView,
    MidTermGoalListCreateView,
)


urlpatterns = [
    path("long-term", LongTermGoalListCreateView.as_view()),
    path("long-term/<int:pk>", LongTermGoalDetailView.as_view()),
    path("mid-term", MidTermGoalListCreateView.as_view()),
    path("mid-term/<int:pk>", MidTermGoalDetailView.as_view()),
]

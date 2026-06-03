from django.urls import path

from apps.planner.views import AdoptSuggestionsView, PlannerSuggestionsView


urlpatterns = [
    path("suggestions", PlannerSuggestionsView.as_view()),
    path("suggestions/adopt", AdoptSuggestionsView.as_view()),
]

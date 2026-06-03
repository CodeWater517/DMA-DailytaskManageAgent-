from django.urls import include, path


urlpatterns = [
    path("api/v1/auth/", include("apps.users.urls")),
    path("api/v1/goals/", include("apps.goals.urls")),
    path("api/v1/", include("apps.tasks.urls")),
    path("api/v1/", include("apps.habits.urls")),
    path("api/v1/imports/", include("apps.imports.urls")),
    path("api/v1/planner/", include("apps.planner.urls")),
]

from django.urls import path

from . import views


app_name = "climbing"
urlpatterns = [
    path("clubs/", views.ClubListCreateView.as_view(), name="club-list"),
    path("clubs/<int:pk>/", views.ClubDetailView.as_view(), name="club-detail"),
    path("climbers/", views.ClimberListCreateView.as_view(), name="climber-list"),
    path("climbers/<int:pk>/", views.ClimberDetailView.as_view(), name="climber-detail"),
    path("mountains/", views.MountainListCreateView.as_view(), name="mountain-list"),
    path("mountains/<int:pk>/", views.MountainDetailView.as_view(), name="mountain-detail"),
    path("ascents/", views.AscentListCreateView.as_view(), name="ascent-list"),
    path("ascents/<int:pk>/", views.AscentDetailView.as_view(), name="ascent-detail"),
    path("ascents/<int:pk>/complete/", views.AscentCompletionView.as_view(), name="ascent-complete"),
    path("participants/", views.ParticipantListCreateView.as_view(), name="participant-list"),
    path("participants/<int:pk>/", views.ParticipantDetailView.as_view(), name="participant-detail"),
    path("statistics/mountain-climbers/", views.MountainClimberCountView.as_view(), name="mountain-climbers"),
    path("statistics/mountains-without-ascents/", views.MountainWithoutAscentsView.as_view(), name="mountains-without-ascents"),
    path("statistics/climber-ascents/", views.ClimberMountainCountView.as_view(), name="climber-ascents"),
    path("reports/ascents/", views.AscentReportView.as_view(), name="ascent-report"),
]

from django.urls import path
from .views import PlanListView,TournamentListView

urlpatterns = [
    path('plans/', PlanListView.as_view()),
    path('tournaments/',TournamentListView.as_view())
]

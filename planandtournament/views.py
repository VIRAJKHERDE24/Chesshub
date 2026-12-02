from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import models
from .models import Tournament, Plan
from .serializer import TournamentSerializer, PlanSerializer


# ── Get all Plans (Basic, Monthly, Custom) ──
class PlanListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        plans = Plan.objects.all()
        serializer = PlanSerializer(plans, many=True)
        return Response(serializer.data)


# ── Get all available Tournament dates ──
class TournamentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tournaments = Tournament.objects.filter(
            is_active=True
        ).exclude(
            booked_slots__gte=models.F('total_slots')
        )
        serializer = TournamentSerializer(tournaments, many=True)
        return Response(serializer.data)
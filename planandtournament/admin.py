from django.contrib import admin
from .models import *
# Register your models here.

@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'sessions_count', 'duration_hours']

@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display  = ['name', 'date', 'start_time', 'end_time', 'booked_slots', 'total_slots', 'is_active']
    list_filter   = ['is_active', 'date']
    list_editable = ['is_active']
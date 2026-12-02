from rest_framework import serializers
from .models import Plan,Tournament

class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ['id', 'name', 'price', 'sessions_count', 'duration_hours', 'is_active']
        

class TournamentSerializer(serializers.ModelSerializer):
      slots_available = serializers.SerializerMethodField()
      is_full = serializers.SerializerMethodField()
      class Meta:
          model = Tournament
          fields = [
               'id', 'name', 'date',
            'start_time', 'end_time',
            'total_slots',
            'slots_available',   
            'is_full',          
            'is_active'
          ]
          
      def get_slots_available(self, obj):
          return obj.slots_available()

      def get_is_full(self, obj):
          return obj.is_full()
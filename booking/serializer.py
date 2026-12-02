from rest_framework import serializers
from planandtournament.models import Plan , Tournament
from .models import Booking , Payment

class TournamentNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tournament
        fields =['id','date','start_time','end_time' ]

class PlanNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model= Plan
        fields = ['id','name','price']
        

class BookingSerializer(serializers.ModelSerializer):
    tournament = TournamentNestedSerializer(read_only = True)  
    plan = PlanNestedSerializer(read_only = True)  
    
    tournament_id = serializers.PrimaryKeyRelatedField(
        queryset=Tournament.objects.all(), source='tournament', write_only=True
    )
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.all(), source='plan', write_only=True
    )
    
    class Meta:
        model = Booking
        fields =[
           'id', 'user','tournament','tournament_id','plan','plan_id','status','rescheduled_date','created_at'
        ]
        read_only_fields = ['user', 'status', 'created_at']
        
        
class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields =[
           'id','user','booking','razorpay_order_id','razorpay_payment_id','razorpay_signature',
            'amount','status','created_at'
        ]
        read_only_fields = [
            'user',
            'razorpay_payment_id',
            'razorpay_signature','status','created_at',
        ]
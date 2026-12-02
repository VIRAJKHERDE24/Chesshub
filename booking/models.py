from django.db import models
from django.db import models
from django.conf import settings
from planandtournament.models import Tournament
from planandtournament.models import Plan


class Booking(models.Model):

    STATUS_CHOICES = [
        ('pending',     'Pending'),
        ('booked',      'Booked'),
        ('cancelled',   'Cancelled'),
        ('rescheduled', 'Rescheduled'),
    ]

    user             = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    tournament       = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name='bookings')
    plan             = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True)
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    rescheduled_date = models.DateField(null=True, blank=True)
    created_at       = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.full_name} - {self.plan.name} - {self.status}"


class Payment(models.Model):

    STATUS_CHOICES = [
        ('created', 'Created'),
        ('success', 'Success'),
        ('failed',  'Failed'),
    ]

    user                = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    booking             = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    razorpay_order_id   = models.CharField(max_length=200)
    razorpay_payment_id = models.CharField(max_length=200, blank=True)
    razorpay_signature  = models.CharField(max_length=500, blank=True)
    amount              = models.DecimalField(max_digits=8, decimal_places=2)
    status              = models.CharField(max_length=20, choices=STATUS_CHOICES, default='created')
    created_at          = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.full_name} - ₹{self.amount} - {self.status}"
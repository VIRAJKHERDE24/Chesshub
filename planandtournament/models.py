from django.db import models

# Create your models here.
class Plan(models.Model):
    PLAN_TYPES = [
        ('basic', 'Basic'),
        ('monthly', 'Monthly'),
        ('custom', 'Custom'),
    ]
    
    name = models.CharField(max_length=20,choices=PLAN_TYPES,unique=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    sessions_count = models.PositiveIntegerField()
    duration_hours = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} - {self.price}"
    
    
class Tournament(models.Model):
    name = models.CharField(max_length=300)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    total_slots = models.PositiveIntegerField(default=20)
    booked_slots = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    def slots_available(self):
        return self.total_slots - self.booked_slots
    
    def is_full(self):
        return self.booked_slots >= self.total_slots
    
    def __str__(self):
        return f" {self.name} - {self.date} ({self.start_time} to {self.end_time})"
from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here
class Register(AbstractUser):
   
    age = models.IntegerField(null=True, blank=True)
    GENDER_CHOICES = [
       ('M', 'Male'),
       ('F', 'Female'),
       ('O', 'Other'),
     ]

    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    image = models.ImageField( upload_to='uploads/')
    otp = models.CharField(max_length=6, null=True, blank=True)  
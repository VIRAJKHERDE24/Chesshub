# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from django.core.mail import send_mail
# from django.conf import settings
# from .models import Register

# @receiver(post_save, sender=Register)
# def send_welcome_email(sender, instance, created, **kwargs):
#     if created:  # only runs when NEW user is created
#         send_mail(
#             subject='Welcome to ChessHub! ♟',
#             message=f'''
# Hi {instance.first_name},

# Welcome to ChessHub! Your account has been created successfully.

# Username : {instance.username}
# Email    : {instance.email}

# You can now login and start booking your tournament slots.

# Play. Compete. Win.
# ChessHub Team
#             ''',
#             from_email=settings.EMAIL_HOST_USER,
#             recipient_list=[instance.email],
#             fail_silently=False,
#         )
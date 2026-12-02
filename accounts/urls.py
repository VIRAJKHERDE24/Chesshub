from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, LoginView, LogoutView,
    DashboardView, UpdateProfileView,
    ForgotPasswordView, ResetPasswordView,
)

urlpatterns = [
    path('register/',        RegisterView.as_view()),       # POST
    path('login/',           LoginView.as_view()),          # POST
    path('logout/',          LogoutView.as_view()),         # POST
    path('dashboard/',       DashboardView.as_view()),      # GET
    path('profile/update/',  UpdateProfileView.as_view()),  # PATCH
    path('token/refresh/',   TokenRefreshView.as_view()),   # POST
    path('forgot-password/', ForgotPasswordView.as_view()), # POST — send OTP
    path('reset-password/',  ResetPasswordView.as_view()),  # POST — verify OTP + new password
]
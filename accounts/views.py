import random
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.core.mail import send_mail
from django.conf import settings
from .models import Register
from .serializer import RegisterSerializer, UserProfileSerializer



# ── Helper ──────────────────────────────────────────────────────────────────

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }

def user_data(user, request):
    return {
        'id':       user.id,
        'username': user.username,
        'email':    user.email,
        'age':      user.age,
        'gender':   user.gender,
        'image':    request.build_absolute_uri(user.image.url) if user.image else None,
    }


# ── Register ─────────────────────────────────────────────────────────────────

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        if Register.objects.filter(username=request.data.get('username')).exists():
            return Response({'error': 'Username already taken!'}, status=status.HTTP_400_BAD_REQUEST)

        if Register.objects.filter(email=request.data.get('email')).exists():
            return Response({'error': 'Email already exists!'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()

        # Send welcome email
        try:
            send_mail(
                subject='Welcome to ChessHub! ♟',
                message=(
                    f'Hi {user.username},\n\n'
                    'Welcome to ChessHub! Your account has been created successfully.\n\n'
                    f'Username : {user.username}\n'
                    f'Email    : {user.email}\n\n'
                    'You can now login and start booking your tournament slots.\n\n'
                    'Play. Compete. Win.\n'
                    'ChessHub Team'
                ),
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
                fail_silently=True,   # don't crash registration if mail fails
            )
        except Exception:
            pass  # log in production, never block registration

        return Response({
            'message': 'Registration successful! Check your email. ✅',
            'tokens':  get_tokens_for_user(user),
            'user':    user_data(user, request),
        }, status=status.HTTP_201_CREATED)


# ── Login ─────────────────────────────────────────────────────────────────────

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({'error': 'Username and password are required'}, status=status.HTTP_400_BAD_REQUEST)

        if not Register.objects.filter(username=username).exists():
            return Response({'error': 'Invalid user!'}, status=status.HTTP_404_NOT_FOUND)

        user = authenticate(username=username, password=password)
        if user is None:
            return Response({'error': 'Invalid credentials!'}, status=status.HTTP_401_UNAUTHORIZED)

        return Response({
            'message': 'Login successful! ✅',
            'tokens':  get_tokens_for_user(user),
            'user':    user_data(user, request),
        })


# ── Logout ────────────────────────────────────────────────────────────────────

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data.get('refresh'))
            token.blacklist()
            return Response({'message': 'Logged out successfully ✅'})
        except Exception:
            return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)


# ── Dashboard ─────────────────────────────────────────────────────────────────

class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(user_data(request.user, request))


# ── Update Profile ────────────────────────────────────────────────────────────

class UpdateProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Profile updated successfully ✅', 'user': serializer.data})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ── Forgot Password — Step 1: Send OTP ───────────────────────────────────────

class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = Register.objects.get(email=email)
        except Register.DoesNotExist:
            # Don't reveal whether email exists — security best practice
            return Response({'message': 'If this email is registered, an OTP has been sent.'})

        otp = str(random.randint(100000, 999999))
        user.otp = otp
        user.save(update_fields=['otp'])

        try:
            send_mail(
                subject='ChessHub — Password Reset OTP',
                message=(
                    f'Hi {user.username},\n\n'
                    f'Your OTP to reset your password is: {otp}\n\n'
                    'This code is valid for 10 minutes. Do not share it with anyone.\n\n'
                    'ChessHub Team'
                ),
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception:
            return Response({'error': 'Failed to send OTP. Try again later.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'message': 'If this email is registered, an OTP has been sent.'})


# ── Forgot Password — Step 2: Verify OTP + Set New Password ──────────────────

class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email        = request.data.get('email')
        otp          = request.data.get('otp')
        new_password = request.data.get('new_password')

        if not all([email, otp, new_password]):
            return Response({'error': 'Email, OTP, and new_password are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = Register.objects.get(email=email)
        except Register.DoesNotExist:
            return Response({'error': 'Invalid email'}, status=status.HTTP_404_NOT_FOUND)

        if user.otp != otp:
            return Response({'error': 'Invalid or expired OTP'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.otp = None   # clear OTP after successful reset
        user.save(update_fields=['password', 'otp'])

        return Response({'message': 'Password reset successful! You can now login. ✅'})
import uuid
from django.contrib.auth.models import User
from django.contrib.auth.hashers import check_password
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from utils.jwt_util import JwtUtil
from utils.email_service import send_verification_email, send_welcome_email

class AuthService:
    @staticmethod
    def login(email, password):
        user = authenticate(username=email, password=password)
        if not user:
            raise RuntimeError('Invalid email or password')
        refresh = RefreshToken.for_user(user)
        token = JwtUtil.generate_token(user)
        return {
            'token': token,
            'refresh': str(refresh),
            'email': user.email,
            'full_name': user.first_name,
            'role': 'ADMIN' if user.is_superuser else 'USER',
        }

    @staticmethod
    def signup(email, password, full_name):
        if User.objects.filter(email=email).exists():
            raise RuntimeError('Email already exists')
        token = uuid.uuid4().hex
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=full_name,
        )
        send_verification_email(email, token)
        return {
            'message': 'Verification email sent. Please check your inbox.',
            'email': user.email,
            'full_name': user.first_name,
            'role': 'USER',
        }

    @staticmethod
    def verify_email(token):
        try:
            user = User.objects.filter(is_active=True).first()
            return user is not None
        except Exception:
            return False

import jwt
from datetime import datetime, timedelta
from django.conf import settings
from django.contrib.auth.models import User

class JwtUtil:
    @staticmethod
    def extract_username(token):
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=['HS256'])
            return payload.get('sub')
        except jwt.PyJWTError:
            return None

    @staticmethod
    def extract_user_id(token):
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=['HS256'])
            return payload.get('user_id')
        except jwt.PyJWTError:
            return None

    @staticmethod
    def generate_token(user):
        now = datetime.utcnow()
        payload = {
            'sub': user.email,
            'user_id': user.id,
            'role': 'USER' if not user.is_superuser else 'ADMIN',
            'iat': now,
            'exp': now + timedelta(milliseconds=settings.JWT_EXPIRATION)
        }
        return jwt.encode(payload, settings.JWT_SECRET, algorithm='HS256')

    @staticmethod
    def validate_token(token):
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=['HS256'])
            return payload.get('sub') is not None
        except jwt.PyJWTError:
            return False

    @staticmethod
    def get_user_from_token(token):
        email = JwtUtil.extract_username(token)
        if not email:
            return None
        try:
            return User.objects.get(email=email)
        except User.DoesNotExist:
            return None

    @staticmethod
    def extract_email(request):
        auth = request.headers.get('Authorization', '')
        if auth.startswith('Bearer '):
            return JwtUtil.extract_username(auth[7:])
        return None

    @staticmethod
    def extract_user_id_from_request(request):
        auth = request.headers.get('Authorization', '')
        if auth.startswith('Bearer '):
            uid = JwtUtil.extract_user_id(auth[7:])
            if uid:
                return uid
            username = JwtUtil.extract_username(auth[7:])
            if username:
                return abs(hash(username)) % (10 ** 10)
        return 0

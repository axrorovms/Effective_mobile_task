import jwt
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.utils.deprecation import MiddlewareMixin
from .models import User

class JWTAuthenticationMiddleware(MiddlewareMixin):
    """
    Custom Middleware to authenticate users via JWT token in Authorization header.
    Sets request.user if token is valid.
    """
    def process_request(self, request):
        auth_header = request.headers.get('Authorization')
        request.user = AnonymousUser()
        
        if not auth_header:
            return
            
        try:
            prefix, token = auth_header.split()
            if prefix.lower() != 'bearer':
                return
        except ValueError:
            return
            
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            return
            
        try:
            user = User.objects.get(id=payload['user_id'])
            if user.is_active:
                request.user = user
        except User.DoesNotExist:
            pass

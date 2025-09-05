# yourapp/auth_backends.py
from .models import User

class CustomAuthBackend:
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            return User.objects.get(username=username, password=password)  # plain text check
        except User.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None

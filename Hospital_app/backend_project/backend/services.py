# backend/services.py
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .models import UserProfile  # adjust import path to wherever UserProfile lives
from django.contrib.auth import login

class LoginResult:
    def __init__(self, user=None, hospital_role=None, error=None):
        self.user = user
        self.hospital_role = hospital_role
        self.error = error

    @property
    def success(self):
        return self.user is not None


def perform_login(request, email, password):
    """
    Validates credentials and logs the user in via Django's session auth.
    Returns a LoginResult - contains user, hospital_role, or an error string.
    """
    try:
        username = User.objects.get(email=email).username
    except User.DoesNotExist:
        return LoginResult(error='Invalid credentials')
    except User.MultipleObjectsReturned:
        return LoginResult(error='Invalid credentials')  # don't leak details

    user = authenticate(request, username=username, password=password)
    if user is None:
        return LoginResult(error='Invalid credentials')

    profile = UserProfile.objects.filter(user=user).first()
    hospital_role = profile.hospital_role if profile else None

    
    login(request, user)

    return LoginResult(user=user, hospital_role=hospital_role)


def perform_sign_up(request, username, email, password, hospital_role):
    """
    Creates a new user and logs them in.
    Returns a LoginResult - contains user, hospital_role, or an error string.
    """
    if User.objects.filter(email=email).exists():
        return LoginResult(error='Email already exists')
    if User.objects.filter(username=username).exists():
        return LoginResult(error='Username already exists')

    user = User.objects.create_user(username=username, email=email, password=password)
    UserProfile.objects.create(user=user, hospital_role=hospital_role)

    login(request, user)

    return LoginResult(user=user, hospital_role=hospital_role)
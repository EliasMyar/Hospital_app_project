# backend/auth.py
# from curses import wrapper
# import token

from django.http import JsonResponse
from .models import AuthToken

def token_required(view_func): 
    def wrapper(request, *args, **kwargs): 
        auth_header = request.headers.get('Authorization', '') 
        if not auth_header.startswith('Token '): 
            return JsonResponse({'error': 'Missing token'}, status=401) 
        try: 
            token = AuthToken.objects.select_related('user').get( key=auth_header.split(' ', 1)[1] )  # Authentication 
        except AuthToken.DoesNotExist: 
            return JsonResponse({'error': 'Invalid token'}, status=401) 
        if token.is_expired(): 
            token.delete() 
            return JsonResponse({'error': 'Token expired'}, status=401) 
        request.auth_user = token.user 
        return view_func(request, *args, **kwargs) 
    return wrapper


def role_required(*allowed_roles):
    def decorator(view_func):
        @token_required
        def wrapper(request, *args, **kwargs):
            if request.auth_user.userprofile.hospital_role not in allowed_roles:
                return JsonResponse({'error': 'Forbidden'}, status=403)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
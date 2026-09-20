# frontend/decorators.py
from functools import wraps
from django.shortcuts import redirect

def token_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('auth_token'):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper
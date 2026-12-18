from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect


def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')

            profile = getattr(request.user, 'profile', None)
            if profile is None or profile.role != role:
                messages.error(request, 'ليس لديك صلاحية لدخول هذه الصفحة.')
                return redirect('home')

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
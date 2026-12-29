from django.utils import timezone


class LastActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.user.is_authenticated:
            from .models import Profile
            Profile.objects.filter(user=request.user).update(last_activity=timezone.now())

        return response
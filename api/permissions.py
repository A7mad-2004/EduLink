from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    message = 'هذه العملية متاحة للطلاب فقط.'

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        profile = getattr(request.user, 'profile', None)
        return profile is not None and profile.role == 'student'
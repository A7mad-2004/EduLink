from django.contrib import admin
from .models import Profile

# Register your models here.

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'is_approved', 'specialization', 'hourly_rate']
    search_fields = ['user__username', 'user__email', 'specialization']
    list_filter = ['role', 'is_approved']
    actions = ['approve_tutors']

    @admin.action(description='اعتماد المدرسين المحددين')
    def approve_tutors(self, request, queryset):
        updated = queryset.filter(role='tutor').update(is_approved=True)
        self.message_user(request, f'تم اعتماد {updated} مدرس.')
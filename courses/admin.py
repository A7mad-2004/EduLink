from django.contrib import admin

# Register your models here.


from .models import Category, Course, Lesson, Enrollment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'tutor', 'category', 'level', 'price', 'is_published']
    search_fields = ['title', 'description', 'tutor__username']
    list_filter = ['category', 'level', 'is_published']


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'order']
    search_fields = ['title', 'course__title']
    list_filter = ['course']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrolled_at']
    search_fields = ['student__username', 'course__title']
    list_filter = ['course']
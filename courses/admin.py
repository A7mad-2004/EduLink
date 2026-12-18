from django.contrib import admin

# Register your models here.
from .models import Category, Course, Enrollment, Lesson

admin.site.register(Category)
admin.site.register(Course)
admin.site.register(Lesson)
admin.site.register(Enrollment)
    
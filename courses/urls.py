from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from .forms import CourseForm, LessonForm
from .models import Course, Lesson
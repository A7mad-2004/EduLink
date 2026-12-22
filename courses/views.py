
# Create your views here.
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from .forms import CourseForm, LessonForm
from .models import Course, Lesson


@role_required('tutor')
def my_courses(request):
    courses = Course.objects.filter(tutor=request.user)
    return render(request, 'courses/my_courses.html', {'courses': courses})


@role_required('tutor')
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.tutor = request.user
            course.save()
            messages.success(request, 'تم إنشاء الكورس بنجاح.')
            return redirect('my_courses')
    else:
        form = CourseForm()
    return render(request, 'courses/course_form.html', {'form': form, 'title': 'كورس جديد'})


@role_required('tutor')
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'تم تعديل الكورس.')
            return redirect('my_courses')
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/course_form.html', {'form': form, 'title': 'تعديل الكورس'})


@role_required('tutor')
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    if request.method == 'POST':
        course.delete()
        messages.success(request, 'تم حذف الكورس.')
        return redirect('my_courses')
    return render(request, 'courses/confirm_delete.html', {'object': course})


@role_required('tutor')
def lesson_create(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk, tutor=request.user)
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            messages.success(request, 'تمت إضافة الدرس.')
            return redirect('my_courses')
    else:
        form = LessonForm()
    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})


@role_required('tutor')
def lesson_update(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk, course__tutor=request.user)
    if request.method == 'POST':
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, 'تم تعديل الدرس.')
            return redirect('my_courses')
    else:
        form = LessonForm(instance=lesson)
    return render(request, 'courses/lesson_form.html', {'form': form, 'course': lesson.course})


@role_required('tutor')
def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk, course__tutor=request.user)
    if request.method == 'POST':
        lesson.delete()
        messages.success(request, 'تم حذف الدرس.')
        return redirect('my_courses')
    return render(request, 'courses/confirm_delete.html', {'object': lesson})

# Create your views here.
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from .forms import CourseForm, LessonForm
from .models import Course, Lesson ,Category,Enrollment
from django.core.paginator import Paginator
from django.db.models import Q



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

def course_list(request):
    courses = Course.objects.filter(
        is_published=True,
        tutor__profile__is_approved=True,
    ).order_by('-created_at')

    q = request.GET.get('q', '')
    category_id = request.GET.get('category', '')

    if q:
        courses = courses.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if category_id:
        courses = courses.filter(category_id=category_id)

    paginator = Paginator(courses, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'courses/course_list.html', {
        'page_obj': page_obj,
        'categories': Category.objects.all(),
        'q': q,
        'category_id': category_id,
    })


def course_detail(request, pk):
    course = get_object_or_404(
        Course, pk=pk, is_published=True, tutor__profile__is_approved=True
    )
    enrollment = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    is_favorite = course.pk in request.session.get('favorites', [])
    return render(request, 'courses/course_detail.html', {
        'course': course,
        'enrollment': enrollment,
        'is_favorite': is_favorite,
    })

@role_required('student')
def enroll(request, pk):
    course = get_object_or_404(
        Course, pk=pk, is_published=True, tutor__profile__is_approved=True
    )
    if request.method == 'POST':
        if Enrollment.objects.filter(student=request.user, course=course).exists():
            messages.warning(request, 'أنت مسجّل في هذا الكورس من قبل.')
        else:
            Enrollment.objects.create(student=request.user, course=course)
            messages.success(request, 'تم تسجيلك في الكورس.')
    return redirect('course_detail', pk=course.pk)


@role_required('student')
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=lesson.course)
    return render(request, 'courses/lesson_detail.html', {
        'lesson': lesson,
        'lessons': lesson.course.lessons.all(),
        'enrollment': enrollment,
        'completed': enrollment.completed_lessons.all(),
    })


@role_required('student')
def complete_lesson(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=lesson.course)
    if request.method == 'POST':
        enrollment.completed_lessons.add(lesson)
        messages.success(request, 'تم تعليم الدرس كمكتمل.')
    return redirect('lesson_detail', pk=lesson.pk)

@role_required('student')
def toggle_favorite(request, pk):
    course = get_object_or_404(
        Course, pk=pk, is_published=True, tutor__profile__is_approved=True
    )
    if request.method == 'POST':
        favorites = request.session.get('favorites', [])
        if course.pk in favorites:
            favorites.remove(course.pk)
            messages.info(request, 'تمت إزالة الكورس من المفضلة.')
        else:
            favorites.append(course.pk)
            messages.success(request, 'تمت إضافة الكورس للمفضلة.')
        request.session['favorites'] = favorites
    return redirect('course_detail', pk=course.pk)


@role_required('student')
def favorites_list(request):
    ids = request.session.get('favorites', [])
    courses = Course.objects.filter(
        pk__in=ids, is_published=True, tutor__profile__is_approved=True
    )
    return render(request, 'courses/favorites.html', {'courses': courses})
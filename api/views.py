from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from courses.models import Course
from tutoring.models import Booking
from .permissions import IsStudent
from .serializers import CourseSerializer, CourseDetailSerializer, BookingSerializer


@api_view(['GET'])
def course_list(request):
    courses = Course.objects.filter(is_published=True, tutor__profile__is_approved=True)
    serializer = CourseSerializer(courses, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk, is_published=True, tutor__profile__is_approved=True)
    serializer = CourseDetailSerializer(course)
    return Response(serializer.data)


@api_view(['GET', 'POST'])
@permission_classes([IsStudent])
def bookings(request):
    # عرض حجوزات الطالب
    if request.method == 'GET':
        my_bookings = Booking.objects.filter(student=request.user)
        serializer = BookingSerializer(my_bookings, many=True)
        return Response(serializer.data)

    # إنشاء حجز جديد
    serializer = BookingSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(student=request.user)
        return Response(serializer.data, status=201)
    else:
        return Response(serializer.errors, status=400)
from rest_framework import serializers

from courses.models import Course, Lesson
from tutoring.models import Booking


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'content', 'order']


class CourseSerializer(serializers.ModelSerializer):
    tutor = serializers.CharField(source='tutor.username', read_only=True)
    category = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'level', 'price', 'tutor', 'category']


class CourseDetailSerializer(serializers.ModelSerializer):
    tutor = serializers.CharField(source='tutor.username', read_only=True)
    category = serializers.CharField(source='category.name', read_only=True)
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'level', 'price', 'tutor', 'category', 'lessons']


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['id', 'slot', 'status', 'note', 'created_at']
        read_only_fields = ['status', 'created_at']

    def validate_slot(self, slot):
        if not slot.tutor.profile.is_approved:
            raise serializers.ValidationError('هذا المدرس غير معتمد.')
        if not slot.is_available():
            raise serializers.ValidationError('هذا الوقت غير متاح للحجز.')
        return slot
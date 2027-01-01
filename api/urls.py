from django.urls import path
from . import views

urlpatterns = [
    path('courses/', views.course_list, name='api_course_list'),
    path('courses/<int:pk>/', views.course_detail, name='api_course_detail'),
    path('bookings/', views.bookings, name='api_bookings'),
]
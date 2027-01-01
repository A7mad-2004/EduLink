from django.urls import path
from . import views

urlpatterns = [
    path('slots/', views.my_slots, name='my_slots'),
    path('tutors/', views.tutor_list, name='tutor_list'),
    path('tutors/<int:pk>/', views.tutor_detail, name='tutor_detail'),
    path('slots/<int:pk>/book/', views.book_slot, name='book_slot'),
    path('bookings/', views.my_bookings, name='my_bookings'),
    path('tutor/bookings/', views.tutor_bookings, name='tutor_bookings'),
    path('bookings/<int:pk>/status/', views.update_booking_status, name='update_booking_status'),
    path('bookings/<int:pk>/review/', views.add_review, name='add_review'),
    path('dashboard/', views.tutor_dashboard, name='tutor_dashboard'),
]
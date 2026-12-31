from django.urls import path
from . import views

urlpatterns = [
    path('slots/', views.my_slots, name='my_slots'),
    path('tutors/', views.tutor_list, name='tutor_list'),
    path('tutors/<int:pk>/', views.tutor_detail, name='tutor_detail'),
    path('slots/<int:pk>/book/', views.book_slot, name='book_slot'),
    path('bookings/', views.my_bookings, name='my_bookings'),
]
from django.urls import path
from . import views

urlpatterns = [
    path('slots/', views.my_slots, name='my_slots'),
]
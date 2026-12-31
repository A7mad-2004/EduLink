from django.db import models
from datetime import datetime
from django.utils import timezone
# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class AvailabilitySlot(models.Model):
    tutor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ['date', 'start_time']

    def __str__(self):
        return f"{self.tutor.username} | {self.date} {self.start_time}-{self.end_time}"
    def start_datetime(self):
        return timezone.make_aware(datetime.combine(self.date, self.start_time))

    def end_datetime(self): # returns the end datetime of the slot
        return timezone.make_aware(datetime.combine(self.date, self.end_time))

    def is_booked(self): #returns true or false if the slot is booked or not
        return self.bookings.filter(status__in=['pending', 'confirmed', 'done']).exists()

    def is_available(self): # returns true or false if the slot is available or not
        return not self.is_booked() and self.start_datetime() > timezone.now()


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('done', 'Done'),
    ]

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    slot = models.ForeignKey(AvailabilitySlot, on_delete=models.CASCADE, related_name='bookings')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.slot} ({self.status})"


class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.booking.student.username} → {self.rating}★"
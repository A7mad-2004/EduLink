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
    ALLOWED_TRANSITIONS = {
        ('pending', 'confirmed'): ['tutor'],
        ('pending', 'cancelled'): ['student', 'tutor'],
        ('confirmed', 'done'): ['tutor'],
        ('confirmed', 'cancelled'): ['student', 'tutor'],
    }

    def change_status(self, new_status, user):
        if user == self.student:
            role = 'student'
        elif user == self.slot.tutor:
            role = 'tutor'
        else:
            return 'ليس لديك صلاحية على هذا الحجز.'

        allowed_roles = self.ALLOWED_TRANSITIONS.get((self.status, new_status))
        if allowed_roles is None:
            return f'لا يمكن تغيير الحالة من {self.status} إلى {new_status}.'
        if role not in allowed_roles:
            return 'ليس لديك صلاحية لهذا الإجراء.'

        now = timezone.now()
        if new_status == 'done' and now < self.slot.end_datetime():
            return 'لا يمكن إنهاء الجلسة قبل انتهاء وقتها.'
        if self.status == 'confirmed' and new_status == 'cancelled' and now >= self.slot.start_datetime():
            return 'لا يمكن إلغاء الجلسة بعد بدايتها.'

        self.status = new_status
        self.save()
        return None    


class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.booking.student.username} → {self.rating}★"
from django.contrib import admin

from tutoring.models import AvailabilitySlot, Booking, Review

# Register your models here.
admin.site.register(AvailabilitySlot)
admin.site.register(Booking)
admin.site.register(Review)
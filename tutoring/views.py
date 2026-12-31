from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Avg
from django.shortcuts import render, redirect ,get_object_or_404

from accounts.decorators import role_required
from .forms import AvailabilitySlotForm
from .models import AvailabilitySlot, Booking, Review


@role_required('tutor')
def my_slots(request):
    if request.method == 'POST':
        form = AvailabilitySlotForm(request.POST, tutor=request.user)
        if form.is_valid():
            slot = form.save(commit=False)
            slot.tutor = request.user
            slot.save()
            messages.success(request, 'تمت إضافة الوقت.')
            return redirect('my_slots')
    else:
        form = AvailabilitySlotForm(tutor=request.user)

    slots = AvailabilitySlot.objects.filter(tutor=request.user)
    return render(request, 'tutoring/my_slots.html', {'form': form, 'slots': slots})

def tutor_list(request):
    tutors = User.objects.filter(profile__role='tutor', profile__is_approved=True)
    return render(request, 'tutoring/tutor_list.html', {'tutors': tutors})


def tutor_detail(request, pk):
    tutor = get_object_or_404(User, pk=pk, profile__role='tutor', profile__is_approved=True)

    slots = []
    for slot in AvailabilitySlot.objects.filter(tutor=tutor):
        if slot.is_available():
            slots.append(slot)

    reviews = Review.objects.filter(booking__slot__tutor=tutor)
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']

    context = {
        'tutor': tutor,
        'slots': slots,
        'reviews': reviews,
        'avg_rating': avg_rating,
    }
    return render(request, 'tutoring/tutor_detail.html', context)


@role_required('student')
def book_slot(request, pk):
    slot = get_object_or_404(AvailabilitySlot, pk=pk, tutor__profile__is_approved=True)

    if request.method == 'POST':
        if slot.is_available():
            note = request.POST.get('note', '')
            Booking.objects.create(student=request.user, slot=slot, note=note)
            messages.success(request, 'تم إرسال طلب الحجز.')
            return redirect('my_bookings')
        else:
            messages.error(request, 'هذا الوقت غير متاح للحجز.')

    return redirect('tutor_detail', pk=slot.tutor.pk)


@role_required('student')
def my_bookings(request):
    bookings = Booking.objects.filter(student=request.user)
    return render(request, 'tutoring/my_bookings.html', {'bookings': bookings})

@role_required('tutor')
def tutor_bookings(request):
    bookings = Booking.objects.filter(slot__tutor=request.user)
    return render(request, 'tutoring/tutor_bookings.html', {'bookings': bookings})


def update_booking_status(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')

    booking = get_object_or_404(Booking, pk=pk)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        error = booking.change_status(new_status, request.user)
        if error:
            messages.error(request, error)
        else:
            messages.success(request, 'تم تحديث حالة الحجز.')

    if request.user == booking.slot.tutor:
        return redirect('tutor_bookings')
    return redirect('my_bookings')
from django.contrib import messages
from django.shortcuts import render, redirect

from accounts.decorators import role_required
from .forms import AvailabilitySlotForm
from .models import AvailabilitySlot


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
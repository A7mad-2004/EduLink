from datetime import datetime

from django import forms
from django.utils import timezone

from .models import AvailabilitySlot,Review


class AvailabilitySlotForm(forms.ModelForm):
    class Meta:
        model = AvailabilitySlot
        fields = ['date', 'start_time', 'end_time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, tutor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tutor = tutor

    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get('date')
        start = cleaned_data.get('start_time')
        end = cleaned_data.get('end_time')

        if not (date and start and end):
            return cleaned_data

        
        if end <= start:
            raise forms.ValidationError('وقت النهاية لازم يكون بعد وقت البداية.')

        
        start_dt = timezone.make_aware(datetime.combine(date, start))
        if start_dt <= timezone.now():
            raise forms.ValidationError('لا يمكن إضافة وقت في الماضي.')

        
        overlap = AvailabilitySlot.objects.filter(
            tutor=self.tutor,
            date=date,
            start_time__lt=end,
            end_time__gt=start,
        )
        if self.instance.pk:
            overlap = overlap.exclude(pk=self.instance.pk)
        if overlap.exists():
            raise forms.ValidationError('هذا الوقت يتداخل مع وقت آخر عندك.')

        return cleaned_data
    class ReviewForm(forms.ModelForm):
         class Meta:
          model = Review
          fields = ['rating', 'comment']
          widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5}),
        }
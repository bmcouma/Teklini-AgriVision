from django import forms

from .models import MonitoringSession


class MonitoringUploadForm(forms.ModelForm):
    class Meta:
        model = MonitoringSession
        fields = ("crop_batch", "source", "confidence_threshold")
        widgets = {"source": forms.FileInput(attrs={"accept": "image/*,video/*"})}
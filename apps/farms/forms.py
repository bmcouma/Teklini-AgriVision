from django import forms

from .models import CropBatch, CropType, Farm, Field


class FarmForm(forms.ModelForm):
    class Meta:
        model = Farm
        fields = ("name", "location")


class FieldForm(forms.ModelForm):
    class Meta:
        model = Field
        fields = ("farm", "name", "area_hectares", "is_active")


class CropTypeForm(forms.ModelForm):
    class Meta:
        model = CropType
        fields = ("name", "variety")


class CropBatchForm(forms.ModelForm):
    class Meta:
        model = CropBatch
        fields = ("field", "crop_type", "name", "planting_date", "expected_harvest_date", "is_active")
        widgets = {
            "planting_date": forms.DateInput(attrs={"type": "date"}),
            "expected_harvest_date": forms.DateInput(attrs={"type": "date"}),
        }
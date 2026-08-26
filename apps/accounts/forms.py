from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import UserProfile


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=UserProfile.Role.choices)
    organization = forms.CharField(max_length=160, required=False)

    class Meta:
        model = get_user_model()
        fields = ("username", "email", "role", "organization", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            user.email = self.cleaned_data["email"]
            user.save(update_fields=["email"])
            user.profile.role = self.cleaned_data["role"]
            user.profile.organization = self.cleaned_data["organization"]
            user.profile.save(update_fields=["role", "organization"])
        return user

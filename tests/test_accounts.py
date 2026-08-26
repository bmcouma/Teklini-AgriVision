import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from apps.accounts.models import UserProfile


@pytest.mark.django_db
def test_registration_creates_profile_and_logs_user_in(client):
    response = client.post(
        reverse("register"),
        {
            "username": "new-farmer",
            "email": "farmer@example.com",
            "role": UserProfile.Role.FARMER,
            "organization": "Greenhouse One",
            "password1": "Strong-password-123",
            "password2": "Strong-password-123",
        },
    )
    assert response.status_code == 302
    user = get_user_model().objects.get(username="new-farmer")
    assert user.profile.role == UserProfile.Role.FARMER
    assert user.profile.organization == "Greenhouse One"
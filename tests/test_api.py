import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.farms.models import Farm


@pytest.mark.django_db
def test_farms_are_scoped_to_authenticated_owner():
    user = get_user_model().objects.create_user(username="farmer", password="pass")
    other = get_user_model().objects.create_user(username="other", password="pass")
    Farm.objects.create(owner=user, name="Visible")
    Farm.objects.create(owner=other, name="Hidden")
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.get("/api/farms/")
    assert response.status_code == 200
    assert [item["name"] for item in response.json()] == ["Visible"]


@pytest.mark.django_db
def test_create_farm_assigns_request_owner():
    user = get_user_model().objects.create_user(username="farmer", password="pass")
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.post("/api/farms/", {"name": "New farm", "location": "North"}, format="json")
    assert response.status_code == 201
    assert Farm.objects.get(name="New farm").owner == user


@pytest.mark.django_db
def test_field_cannot_be_created_for_another_users_farm():
    user = get_user_model().objects.create_user(username="farmer", password="pass")
    other = get_user_model().objects.create_user(username="other", password="pass")
    farm = Farm.objects.create(owner=other, name="Hidden")
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.post(
        "/api/fields/", {"farm": str(farm.id), "name": "Blocked", "is_active": True}, format="json"
    )
    assert response.status_code == 400

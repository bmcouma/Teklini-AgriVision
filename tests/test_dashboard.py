from datetime import date

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.farms.models import CropBatch, CropType, Farm, Field
from apps.monitoring.models import Detection, HarvestPrediction, MonitoringSession

User = get_user_model()


@pytest.fixture
def analytics_setup():
    user = User.objects.create_user(username="farmer", password="pass")
    other = User.objects.create_user(username="other", password="pass")

    farm = Farm.objects.create(owner=user, name="North Farm")
    Farm.objects.create(owner=other, name="Hidden Farm")
    field = Field.objects.create(farm=farm, name="Block A", area_hectares=2.5)
    crop_type = CropType.objects.create(name="Tomato", variety="Roma")
    batch = CropBatch.objects.create(
        field=field,
        crop_type=crop_type,
        name="Spring batch",
        planting_date=date(2026, 5, 1),
    )

    session = MonitoringSession.objects.create(
        crop_batch=batch,
        created_by=user,
        source="monitoring/sources/test.jpg",
        status=MonitoringSession.Status.COMPLETED,
    )
    MonitoringSession.objects.create(
        crop_batch=batch,
        created_by=other,
        source="monitoring/sources/hidden.jpg",
        status=MonitoringSession.Status.COMPLETED,
    )

    Detection.objects.create(session=session, class_name="fully_ripened", confidence=0.91, frame_index=1)
    Detection.objects.create(session=session, class_name="green", confidence=0.88, frame_index=2)
    HarvestPrediction.objects.create(session=session, category="ready_now", confidence=0.91, factors={})
    HarvestPrediction.objects.create(session=session, category="within_4_7_days", confidence=0.88, factors={})

    return {"user": user, "farm": farm, "session": session}


@pytest.mark.django_db
def test_dashboard_requires_login(client):
    response = client.get(reverse("dashboard"))
    assert response.status_code == 302
    assert "accounts/login" in response["Location"]


@pytest.mark.django_db
def test_dashboard_renders_analytics_charts(client, analytics_setup):
    client.force_login(analytics_setup["user"])
    response = client.get(reverse("dashboard"))
    assert response.status_code == 200
    assert b"Harvest readiness trends" in response.content
    assert b"chart-data" in response.content
    assert b"North Farm" in response.content


@pytest.mark.django_db
def test_analytics_summary_is_scoped_to_owner(analytics_setup):
    client = APIClient()
    client.force_authenticate(user=analytics_setup["user"])
    response = client.get("/api/analytics/summary/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["farm_count"] == 1
    assert payload["scan_count"] == 1
    assert payload["detection_count"] == 2
    assert payload["ready_count"] == 1
    assert payload["farm_performance"]["labels"] == ["North Farm"]
    assert payload["ripeness_distribution"]["data"] == [1, 1]


@pytest.mark.django_db
def test_analytics_summary_excludes_other_users_data(analytics_setup):
    other = User.objects.get(username="other")
    client = APIClient()
    client.force_authenticate(user=other)
    response = client.get("/api/analytics/summary/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["farm_count"] == 1
    assert payload["scan_count"] == 1
    assert payload["detection_count"] == 0


@pytest.mark.django_db
def test_analytics_summary_days_parameter(analytics_setup):
    client = APIClient()
    client.force_authenticate(user=analytics_setup["user"])
    response = client.get("/api/analytics/summary/?days=14")
    assert response.status_code == 200
    assert len(response.json()["scan_activity"]["labels"]) == 14


@pytest.mark.django_db
def test_harvest_trends_group_by_date(analytics_setup):
    session = analytics_setup["session"]
    HarvestPrediction.objects.create(
        session=session,
        category="monitor",
        confidence=0.75,
        factors={},
    )
    HarvestPrediction.objects.filter(session=session).update(created_at=timezone.now())

    client = APIClient()
    client.force_authenticate(user=analytics_setup["user"])
    payload = client.get("/api/analytics/summary/").json()
    total_predictions = sum(sum(values) for values in zip(*[d["data"] for d in payload["harvest_trends"]["datasets"]]))
    assert total_predictions == 3

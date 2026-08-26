from datetime import timedelta

from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.farms.models import CropBatch, Farm, Field
from apps.monitoring.models import Detection, HarvestPrediction, MonitoringSession

HARVEST_CATEGORY_ORDER = [
    "ready_now",
    "within_1_3_days",
    "within_4_7_days",
    "within_7_14_days",
    "monitor",
    "not_ready",
]

HARVEST_CATEGORY_LABELS = dict(HarvestPrediction.Category.choices)

RIPENESS_COLORS = {
    "fully_ripened": "#c0392b",
    "half_ripened": "#f4c95d",
    "green": "#2f7658",
}

HARVEST_COLORS = {
    "ready_now": "#2f7658",
    "within_1_3_days": "#5a9e78",
    "within_4_7_days": "#f4c95d",
    "within_7_14_days": "#e67e22",
    "monitor": "#7f8c8d",
    "not_ready": "#bdc3c7",
}


def get_user_farms(user):
    return Farm.objects.filter(owner=user)


def get_user_sessions(user):
    return MonitoringSession.objects.filter(created_by=user)


def get_summary_metrics(farms, sessions):
    return {
        "farm_count": farms.count(),
        "field_count": Field.objects.filter(farm__in=farms, is_active=True).count(),
        "batch_count": CropBatch.objects.filter(field__farm__in=farms, is_active=True).count(),
        "scan_count": sessions.count(),
        "detection_count": Detection.objects.filter(session__in=sessions).count(),
        "ready_count": HarvestPrediction.objects.filter(session__in=sessions, category="ready_now").count(),
    }


def _date_labels(days):
    today = timezone.localdate()
    return [(today - timedelta(days=offset)).isoformat() for offset in range(days - 1, -1, -1)]


def _format_date_label(iso_date):
    year, month, day = iso_date.split("-")
    return f"{int(month)}/{int(day)}"


def get_harvest_trends(sessions, days=30):
    since = timezone.now() - timedelta(days=days)
    rows = (
        HarvestPrediction.objects.filter(session__in=sessions, created_at__gte=since)
        .annotate(date=TruncDate("created_at"))
        .values("date", "category")
        .annotate(count=Count("id"))
    )

    counts = {(row["date"].isoformat(), row["category"]): row["count"] for row in rows}
    labels = _date_labels(days)
    datasets = []
    for category in HARVEST_CATEGORY_ORDER:
        datasets.append(
            {
                "label": HARVEST_CATEGORY_LABELS[category],
                "data": [counts.get((label, category), 0) for label in labels],
                "backgroundColor": HARVEST_COLORS[category],
                "borderColor": HARVEST_COLORS[category],
                "borderWidth": 1,
            }
        )

    return {
        "labels": [_format_date_label(label) for label in labels],
        "datasets": datasets,
    }


def get_ripeness_distribution(sessions):
    rows = (
        Detection.objects.filter(session__in=sessions)
        .values("class_name")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    labels = []
    data = []
    colors = []
    for row in rows:
        name = row["class_name"]
        labels.append(name.replace("_", " ").title())
        data.append(row["count"])
        colors.append(RIPENESS_COLORS.get(name, "#95a5a6"))

    return {"labels": labels, "data": data, "colors": colors}


def get_farm_performance(farms, sessions):
    rows = (
        sessions.filter(status=MonitoringSession.Status.COMPLETED)
        .values("crop_batch__field__farm_id", "crop_batch__field__farm__name")
        .annotate(
            scans=Count("id", distinct=True),
            detections=Count("detections", distinct=True),
            ready=Count(
                "predictions",
                filter=Q(predictions__category="ready_now"),
                distinct=True,
            ),
        )
        .order_by("-scans")
    )

    farm_names = []
    scan_counts = []
    detection_counts = []
    ready_counts = []
    ready_rates = []

    for row in rows:
        farm_names.append(row["crop_batch__field__farm__name"] or "Unknown")
        scans = row["scans"]
        ready = row["ready"]
        scan_counts.append(scans)
        detection_counts.append(row["detections"])
        ready_counts.append(ready)
        ready_rates.append(round((ready / scans) * 100, 1) if scans else 0)

    if not farm_names and farms.exists():
        for farm in farms.order_by("name"):
            farm_names.append(farm.name)
            scan_counts.append(0)
            detection_counts.append(0)
            ready_counts.append(0)
            ready_rates.append(0)

    return {
        "labels": farm_names,
        "scans": scan_counts,
        "detections": detection_counts,
        "ready": ready_counts,
        "ready_rates": ready_rates,
    }


def get_crop_statistics(farms):
    rows = (
        CropBatch.objects.filter(field__farm__in=farms)
        .values("crop_type__name", "crop_type__variety")
        .annotate(
            batches=Count("id", distinct=True),
            scans=Count("monitoring_sessions", distinct=True),
            detections=Count("monitoring_sessions__detections", distinct=True),
            ready=Count(
                "monitoring_sessions__predictions",
                filter=Q(monitoring_sessions__predictions__category="ready_now"),
                distinct=True,
            ),
        )
        .order_by("-scans", "crop_type__name")
    )

    labels = []
    batches = []
    scans = []
    detections = []
    ready = []

    for row in rows:
        label = row["crop_type__name"]
        if row["crop_type__variety"]:
            label = f"{label} ({row['crop_type__variety']})"
        labels.append(label)
        batches.append(row["batches"])
        scans.append(row["scans"])
        detections.append(row["detections"])
        ready.append(row["ready"])

    return {
        "labels": labels,
        "batches": batches,
        "scans": scans,
        "detections": detections,
        "ready": ready,
    }


def get_scan_activity(sessions, days=30):
    since = timezone.now() - timedelta(days=days)
    rows = (
        sessions.filter(created_at__gte=since)
        .annotate(date=TruncDate("created_at"))
        .values("date")
        .annotate(count=Count("id"))
    )

    counts = {row["date"].isoformat(): row["count"] for row in rows}
    labels = _date_labels(days)
    data = [counts.get(label, 0) for label in labels]

    return {
        "labels": [_format_date_label(label) for label in labels],
        "data": data,
    }


def build_analytics_payload(user, days=30):
    farms = get_user_farms(user)
    sessions = get_user_sessions(user)
    return {
        **get_summary_metrics(farms, sessions),
        "harvest_trends": get_harvest_trends(sessions, days=days),
        "ripeness_distribution": get_ripeness_distribution(sessions),
        "farm_performance": get_farm_performance(farms, sessions),
        "crop_statistics": get_crop_statistics(farms),
        "scan_activity": get_scan_activity(sessions, days=days),
    }

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.monitoring.models import MonitoringSession

from .services import build_analytics_payload, get_user_sessions


@login_required
def dashboard(request):
    payload = build_analytics_payload(request.user)
    recent_sessions = (
        get_user_sessions(request.user).select_related("crop_batch").order_by("-created_at")[:8]
    )
    return render(
        request,
        "dashboard.html",
        {
            "farm_count": payload["farm_count"],
            "field_count": payload["field_count"],
            "batch_count": payload["batch_count"],
            "scan_count": payload["scan_count"],
            "detection_count": payload["detection_count"],
            "ready_count": payload["ready_count"],
            "recent_sessions": recent_sessions,
            "chart_data": {
                "harvest_trends": payload["harvest_trends"],
                "ripeness_distribution": payload["ripeness_distribution"],
                "farm_performance": payload["farm_performance"],
                "crop_statistics": payload["crop_statistics"],
                "scan_activity": payload["scan_activity"],
            },
        },
    )

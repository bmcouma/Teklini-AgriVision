from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.farms.models import CropBatch

from .forms import MonitoringUploadForm
from .models import MonitoringSession
from .services import process_session


@login_required
def monitoring_list(request):
    form = MonitoringUploadForm(request.POST or None, request.FILES or None)
    form.fields["crop_batch"].queryset = CropBatch.objects.filter(field__farm__owner=request.user, is_active=True)
    if request.method == "POST" and form.is_valid():
        session = form.save(commit=False)
        session.created_by = request.user
        session.save()
        return redirect("monitoring-detail", session_id=session.id)
    sessions = (
        MonitoringSession.objects.filter(created_by=request.user)
        .select_related("crop_batch")
        .order_by("-created_at")
    )
    return render(request, "monitoring/list.html", {"form": form, "sessions": sessions})


@login_required
def monitoring_detail(request, session_id):
    session = get_object_or_404(
        MonitoringSession.objects.prefetch_related("detections", "predictions"),
        id=session_id,
        created_by=request.user,
    )
    return render(request, "monitoring/detail.html", {"session": session})


@login_required
def monitoring_analyze(request, session_id):
    session = get_object_or_404(MonitoringSession, id=session_id, created_by=request.user)
    if request.method == "POST":
        process_session(session)
    return redirect("monitoring-detail", session_id=session.id)
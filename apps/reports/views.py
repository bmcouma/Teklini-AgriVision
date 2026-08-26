from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from apps.monitoring.models import MonitoringSession

from .services import session_csv, session_pdf


@login_required
def csv_report(request, session_id):
    session = get_object_or_404(MonitoringSession, id=session_id, created_by=request.user)
    response = HttpResponse(session_csv(session), content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="monitoring-{session.id}.csv"'
    return response


@login_required
def pdf_report(request, session_id):
    session = get_object_or_404(MonitoringSession, id=session_id, created_by=request.user)
    response = HttpResponse(session_pdf(session).read(), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="monitoring-{session.id}.pdf"'
    return response

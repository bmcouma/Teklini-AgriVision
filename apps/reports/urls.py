from django.urls import path

from .views import csv_report, pdf_report

urlpatterns = [
    path("<uuid:session_id>/csv/", csv_report, name="session-csv"),
    path("<uuid:session_id>/pdf/", pdf_report, name="session-pdf"),
]

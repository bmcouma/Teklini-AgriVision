from django.contrib import admin

from .models import Detection, HarvestPrediction, MonitoringSession

admin.site.register([MonitoringSession, Detection, HarvestPrediction])

from django.urls import path

from .views import manage_batches, manage_crop_types, manage_farms, manage_fields

urlpatterns = [
    path("", manage_farms, name="farm-management"),
    path("fields/", manage_fields, name="field-management"),
    path("batches/", manage_batches, name="batch-management"),
    path("crop-types/", manage_crop_types, name="crop-type-management"),
]
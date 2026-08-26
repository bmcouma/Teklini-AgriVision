import uuid
from datetime import timedelta

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Farm(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="farms")
    name = models.CharField(max_length=160)
    location = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Field(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="fields")
    name = models.CharField(max_length=160)
    area_hectares = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)]
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.farm.name} / {self.name}"


class CropType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    variety = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name


class CropBatch(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name="batches")
    crop_type = models.ForeignKey(CropType, on_delete=models.PROTECT, related_name="batches")
    name = models.CharField(max_length=160)
    planting_date = models.DateField()
    expected_harvest_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.expected_harvest_date:
            self.expected_harvest_date = self.planting_date + timedelta(days=90)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

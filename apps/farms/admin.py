from django.contrib import admin

from .models import CropBatch, CropType, Farm, Field

admin.site.register([Farm, Field, CropType, CropBatch])

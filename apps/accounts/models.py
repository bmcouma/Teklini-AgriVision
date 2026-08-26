from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    class Role(models.TextChoices):
        FARMER = "farmer", "Farmer"
        AGRONOMIST = "agronomist", "Agronomist"
        MANAGER = "manager", "Manager"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.FARMER)
    organization = models.CharField(max_length=160, blank=True)

    def __str__(self):
        return f"{self.user.username} profile"

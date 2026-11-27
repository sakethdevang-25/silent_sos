from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.db import models
from django.contrib.auth.models import User

class TrustedContact(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trusted_contacts')
    name = models.CharField(max_length=100)
    phone = models.CharField(
    max_length=15,
    validators=[RegexValidator(r'^\+\d{10,15}$', message="Enter phone in E.164 format, e.g. +91XXXXXXXXXX")]
   )
    email = models.EmailField()

    def __str__(self):
        return f"{self.name} ({self.phone})"


class SOSAlert(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sos_alerts',
        verbose_name="Triggered By"
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Alert Time"
    )
    latitude = models.FloatField(
        blank=True,
        null=True,
        verbose_name="Latitude"
    )
    longitude = models.FloatField(
        blank=True,
        null=True,
        verbose_name="Longitude"
    )
    message = models.TextField(
        blank=True,
        verbose_name="Message"
    )

    class Meta:
        ordering = ['-timestamp']  # newest alerts first
        verbose_name = "SOS Alert"
        verbose_name_plural = "SOS Alerts"

    def __str__(self):
        return f"SOS from {self.user.username} at {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
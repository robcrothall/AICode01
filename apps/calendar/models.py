"""Calendar models"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import Tenant
from apps.residents.models import Resident

User = get_user_model()


class Event(models.Model):
    """Calendar events"""
    tenant = models.ForeignKey(
        Tenant, on_delete=models.CASCADE, related_name='events')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    event_date = models.DateField(db_index=True)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)

    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='created_events')
    is_birthday = models.BooleanField(default=False)
    related_resident = models.ForeignKey(
        Resident, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='birthday_events'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['event_date', 'start_time']
        indexes = [
            models.Index(fields=['tenant', 'event_date']),
            models.Index(fields=['is_birthday']),
        ]

    def __str__(self):
        return f"{self.title} - {self.event_date}"

"""Residents app - People/Resident management"""
from django.db import models
from apps.core.models import Tenant


class Resident(models.Model):
    """Represents a resident of a complex"""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('deceased', 'Deceased'),
        ('archived', 'Archived'),
    ]

    tenant = models.ForeignKey(
        Tenant, on_delete=models.CASCADE, related_name='residents')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    given_name = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    apartment_unit = models.CharField(max_length=50)
    move_in_date = models.DateField()
    move_out_date = models.DateField(blank=True, null=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='active', db_index=True)
    emergency_contact = models.CharField(max_length=255, blank=True)
    emergency_phone = models.CharField(max_length=20, blank=True)

    # Encrypted PII
    encrypted_ssn = models.CharField(
        max_length=255, blank=True, null=True, help_text="Social Security / ID Number - encrypted")

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']
        unique_together = ('tenant', 'apartment_unit', 'move_in_date')
        indexes = [
            models.Index(fields=['tenant', 'status']),
            models.Index(fields=['first_name', 'last_name']),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.apartment_unit})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def is_current_resident(self):
        """Check if resident is currently active"""
        from django.utils import timezone
        today = timezone.now().date()
        return (
            self.status == 'active' and
            self.move_in_date <= today and
            (self.move_out_date is None or self.move_out_date > today)
        )


class ResidentContact(models.Model):
    """Additional contact information for residents"""
    CONTACT_TYPE_CHOICES = [
        ('family', 'Family Member'),
        ('friend', 'Friend'),
        ('doctor', 'Doctor'),
        ('other', 'Other'),
    ]

    resident = models.ForeignKey(
        Resident, on_delete=models.CASCADE, related_name='contacts')
    contact_type = models.CharField(
        max_length=20, choices=CONTACT_TYPE_CHOICES)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    relationship = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['contact_type', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_contact_type_display()})"

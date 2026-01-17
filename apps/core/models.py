"""
Core app - Multi-tenancy models
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import json

User = get_user_model()


class Tenant(models.Model):
    """Represents a residential complex"""
    name = models.CharField(max_length=255, unique=True)
    code = models.SlugField(
        unique=True, help_text="Unique identifier for the complex")
    description = models.TextField(blank=True, null=True)
    timezone = models.CharField(max_length=63, default='Africa/Johannesburg')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.name


class TenantUser(models.Model):
    """Many-to-many relationship between User and Tenant with role assignment"""
    ROLE_CHOICES = [
        ('super_admin', 'Super Administrator'),
        ('complex_admin', 'Complex Administrator'),
        ('staff', 'Staff Member'),
        ('resident', 'Resident'),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='tenant_assignments')
    tenant = models.ForeignKey(
        Tenant, on_delete=models.CASCADE, related_name='user_assignments')
    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default='resident')
    is_active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'tenant')
        ordering = ['tenant', 'user']
        indexes = [
            models.Index(fields=['user', 'tenant']),
            models.Index(fields=['role']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.tenant.name} ({self.role})"


class AuditLog(models.Model):
    """Track all changes for compliance and audit purposes"""
    ACTION_CHOICES = [
        ('created', 'Created'),
        ('updated', 'Updated'),
        ('deleted', 'Deleted'),
        ('accessed', 'Accessed'),
    ]

    tenant = models.ForeignKey(
        Tenant, on_delete=models.CASCADE, related_name='audit_logs')
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100)
    object_id = models.IntegerField()
    object_repr = models.CharField(max_length=255, blank=True)
    changes = models.JSONField(
        default=dict, blank=True, help_text="JSON of field changes")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['tenant', 'timestamp']),
            models.Index(fields=['model_name', 'object_id']),
            models.Index(fields=['action']),
        ]

    def __str__(self):
        return f"{self.get_action_display()} {self.model_name}:{self.object_id} by {self.user}"

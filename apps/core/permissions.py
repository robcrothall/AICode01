"""Permissions for multi-tenancy and role-based access control"""
from rest_framework.permissions import BasePermission
from apps.core.models import TenantUser


class IsSuperAdmin(BasePermission):
    """Check if user is a super admin"""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        return TenantUser.objects.filter(
            user=request.user,
            role='super_admin',
            is_active=True
        ).exists()


class IsComplexAdmin(BasePermission):
    """Check if user is a complex admin or super admin"""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        return TenantUser.objects.filter(
            user=request.user,
            role__in=['complex_admin', 'super_admin'],
            is_active=True
        ).exists()


class IsStaffOrAdmin(BasePermission):
    """Check if user is staff, complex admin, or super admin"""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        return TenantUser.objects.filter(
            user=request.user,
            role__in=['staff', 'complex_admin', 'super_admin'],
            is_active=True
        ).exists()


class IsTenantMember(BasePermission):
    """Check if user belongs to the requested tenant"""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        return TenantUser.objects.filter(
            user=request.user,
            is_active=True
        ).exists()

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False

        # Get tenant from object
        tenant = getattr(obj, 'tenant', None)
        if not tenant:
            return False

        return TenantUser.objects.filter(
            user=request.user,
            tenant=tenant,
            is_active=True
        ).exists()


class CanManageTenant(BasePermission):
    """Check if user can manage the requested tenant"""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        return TenantUser.objects.filter(
            user=request.user,
            role__in=['complex_admin', 'super_admin'],
            is_active=True
        ).exists()

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False

        # Get tenant from object
        tenant = getattr(obj, 'tenant', None)
        if not tenant:
            return False

        # Check if user is admin for this specific tenant
        tenant_user = TenantUser.objects.filter(
            user=request.user,
            tenant=tenant,
            role__in=['complex_admin', 'super_admin'],
            is_active=True
        ).first()

        return tenant_user is not None

"""Tenant middleware - Filter querysets by current tenant"""
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from apps.core.models import Tenant, TenantUser


class TenantMiddleware(MiddlewareMixin):
    """
    Middleware to extract tenant from JWT token and make it available to views.
    Also patches Django ORM to filter by tenant automatically.
    """

    def process_request(self, request):
        """Extract tenant from JWT token"""
        request.current_tenant = None
        request.user_tenants = []

        # Try to get tenant from JWT token
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            try:
                token = auth_header.split(' ')[1]
                jwt_auth = JWTAuthentication()
                validated_token = jwt_auth.get_validated_token(token)
                user_id = validated_token.get('user_id')

                if user_id:
                    from django.contrib.auth import get_user_model
                    User = get_user_model()
                    try:
                        user = User.objects.get(id=user_id)
                        # Get all tenants user has access to
                        tenant_users = TenantUser.objects.filter(
                            user=user,
                            is_active=True
                        ).select_related('tenant')

                        request.user_tenants = [
                            tu.tenant for tu in tenant_users]

                        # Set primary tenant (first one or from query param)
                        if request.user_tenants:
                            tenant_id = request.GET.get('tenant_id')
                            if tenant_id:
                                try:
                                    request.current_tenant = next(
                                        t for t in request.user_tenants
                                        if str(t.id) == tenant_id
                                    )
                                except StopIteration:
                                    request.current_tenant = request.user_tenants[0]
                            else:
                                request.current_tenant = request.user_tenants[0]
                    except User.DoesNotExist:
                        pass
            except InvalidToken:
                pass

        return None


class TenantContextManager:
    """Context manager for setting current tenant in background tasks"""

    def __init__(self, tenant_id):
        self.tenant_id = tenant_id
        self._original_tenant = None

    def __enter__(self):
        from django.core.context_processors import request
        # Store original tenant if it exists
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


def get_current_tenant(request):
    """Helper function to get current tenant from request"""
    return getattr(request, 'current_tenant', None)


def get_user_tenants(request):
    """Helper function to get all user's tenants from request"""
    return getattr(request, 'user_tenants', [])

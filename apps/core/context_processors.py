"""Context processor for template access to tenant information"""


def tenant_context(request):
    """Add tenant information to template context"""
    return {
        'current_tenant': getattr(request, 'current_tenant', None),
        'user_tenants': getattr(request, 'user_tenants', []),
    }

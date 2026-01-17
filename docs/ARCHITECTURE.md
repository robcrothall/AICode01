# SPRV Next Gen - Architecture Guide

## Multi-Tenancy Architecture

SPRV Next Gen uses a **shared schema multi-tenancy** approach, where all tenants' data lives in a single mariadb database with a `tenant_id` column for isolation.

### Why Shared Schema?

✅ **Advantages:**
- Simpler deployment (single DB connection)
- Efficient resource usage
- Easier backups and restores
- Simplified development workflow

❌ **Tradeoffs:**
- Requires strict tenant isolation in code (can't forget to filter)
- All tenants share database capacity

## Core Components

### 1. Tenant Model

Represents a residential complex:

```python
class Tenant(models.Model):
    name = CharField()              # "Settlers Park Retirement Village"
    code = SlugField()              # "settlers-park"
    timezone = CharField()          # "Africa/Johannesburg"
    is_active = BooleanField()      # Can be deactivated
```

### 2. User Model (Custom)

Extended AbstractUser with role assignment:

```python
class User(AbstractUser):
    role = CharField()              # Super admin/Complex admin/Staff/Resident
    phone = CharField()
    avatar = ImageField()
    is_email_verified = BooleanField()
```

**Note**: Users don't have direct tenant assignment. Use TenantUser M2M instead.

### 3. TenantUser Model (M2M Junction)

Assigns users to tenants with role override:

```python
class TenantUser(models.Model):
    user = ForeignKey(User)         # Which user
    tenant = ForeignKey(Tenant)     # Which complex
    role = CharField()              # Their role in THIS complex
    is_active = BooleanField()      # Can disable per tenant
```

**Why M2M?**
- Users can belong to multiple complexes
- Different roles per complex (e.g., Admin in Settlers Park, Resident in Sunset Gardens)
- Flexible permission management

### 4. TenantMiddleware

Automatically extracts tenant from JWT token on each request:

```python
# In middleware.py
request.current_tenant          # The active tenant for this request
request.user_tenants            # List of all user's tenants
```

**How it works:**
1. Extract JWT token from Authorization header
2. Decode token to get user_id
3. Query TenantUser to find user's tenants
4. Set `request.current_tenant` to primary tenant
5. Views use this to filter querysets

### 5. Tenant Isolation Pattern

All models with tenant data include:

```python
class Resident(models.Model):
    tenant = ForeignKey(Tenant, on_delete=models.CASCADE)
    # ... other fields
```

All views filter by current tenant:

```python
def get_queryset(self):
    tenant = self.request.current_tenant
    return Resident.objects.filter(tenant=tenant)
```

This is **not optional** - forgetting this is a data leak!

## Data Model

```
Tenant
  ├── TenantUser (M2M)
  │   └── User
  │       ├── assigned_tasks
  │       └── created_tasks
  ├── Residents
  │   └── ResidentContact
  ├── Tasks
  │   └── TaskComment
  ├── Events
  └── AuditLog
```

## Role Hierarchy

```
┌─────────────────────────────────────────────────────┐
│ Super Admin                                         │
│ - Manage all complexes/tenants                      │
│ - Create new tenants                                │
│ - Manage complex admins                             │
│ - View all data (with tenant filter)                │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ Complex Admin (per tenant)                          │
│ - Manage residents in their complex                 │
│ - Create tasks and events                           │
│ - Assign staff members                              │
│ - View all resident/task data in complex            │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ Staff Member (per tenant)                           │
│ - View residents                                    │
│ - Create/manage tasks                               │
│ - View all tasks                                    │
│ - Comment on tasks                                  │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ Resident                                            │
│ - View own profile                                  │
│ - View assigned tasks only                          │
│ - Comment on own tasks                              │
│ - View calendar/events                              │
└─────────────────────────────────────────────────────┘
```

## API Structure

### Endpoints

```
POST   /api/auth/login/              # Login (email + password)
POST   /api/auth/logout/             # Logout
POST   /api/auth/register/           # Register new user
GET    /api/auth/me/                 # Get current user
POST   /api/auth/token/refresh/      # Refresh JWT token

GET    /api/residents/               # List residents (tenant filtered)
POST   /api/residents/               # Create resident
GET    /api/residents/{id}/          # Get resident
PUT    /api/residents/{id}/          # Update resident
DELETE /api/residents/{id}/          # Archive resident
GET    /api/residents/{id}/contacts/ # Get resident's contacts
POST   /api/residents/{id}/contacts/ # Add contact

GET    /api/tasks/                   # List tasks
POST   /api/tasks/                   # Create task
GET    /api/tasks/{id}/              # Get task
PUT    /api/tasks/{id}/              # Update task
POST   /api/tasks/{id}/mark_complete/ # Complete task
POST   /api/tasks/{id}/add_comment/  # Add comment

GET    /api/events/                  # List events
POST   /api/events/                  # Create event
GET    /api/events/{id}/             # Get event
PUT    /api/events/{id}/             # Update event
GET    /api/events/birthdays/        # Get upcoming birthdays
GET    /api/events/by_month/         # Get events by month

GET    /api/docs/                    # Swagger UI
GET    /api/redoc/                   # ReDoc
GET    /api/schema/                  # OpenAPI schema
```

### Authentication

All endpoints (except `/auth/login/`, `/auth/register/`) require JWT token:

```
Authorization: Bearer <access_token>
```

Tokens last 15 minutes. Use refresh token to get new access token:

```
POST /api/auth/token/refresh/
{
  "refresh": "<refresh_token>"
}
```

## Permission System

### Permission Classes

```python
# apps/core/permissions.py

IsSuperAdmin()          # Only super admins
IsComplexAdmin()        # Complex admin or super admin
IsStaffOrAdmin()        # Staff, admin, or super admin
IsTenantMember()        # Any user in tenant
CanManageTenant()       # Admin for that specific tenant
```

### Usage in Views

```python
class ResidentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsTenantMember]

    def perform_create(self, serializer):
        # Admins can create, residents cannot
        required_permission = CanManageTenant()
        # Check permission...
```

## Query Filtering Pattern

**Every viewset must filter by tenant:**

```python
def get_queryset(self):
    tenant = self.request.current_tenant
    if not tenant:
        return Model.objects.none()  # Never return all data!

    return Model.objects.filter(tenant=tenant)
```

## Audit Logging

All changes are logged to AuditLog for compliance:

```python
class AuditLog(models.Model):
    tenant = ForeignKey(Tenant)
    user = ForeignKey(User)         # Who made the change
    action = CharField()             # created/updated/deleted/accessed
    model_name = CharField()         # "Resident", "Task", etc
    object_id = IntegerField()      # ID of changed object
    changes = JSONField()           # {"first_name": ["John", "Jane"]}
    timestamp = DateTimeField()     # When
```

**Note**: Not yet auto-populated. To be added in Phase 2 with signals.

## Testing Strategy

### Unit Tests
- Test models in isolation
- Test serializers
- Test permissions

### Integration Tests
- Test full API flows
- Test tenant isolation
- Test authentication

### Fixture Setup
See `tests/conftest.py` for factories and fixtures:

```python
@pytest.fixture
def tenant_with_users(db):
    """Create tenant + admin + resident"""
    return {
        'tenant': TenantFactory(),
        'admin': UserFactory(role='complex_admin'),
        'resident': UserFactory(role='resident'),
    }
```

## Settings By Environment

### Local (SQLite, Debug=True)
```python
# config/settings/local.py
DEBUG = True
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3'}}
CORS_ALLOW_ALL_ORIGINS = True  # For development
```

### Staging/Production (mariadb, Debug=False)
```python
# config/settings/production.py
DEBUG = False
DATABASES = {'default': {'ENGINE': 'django.db.backends.mariadb'}}
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
```

## Deployment Considerations

1. **Database**: Use mariadb 8.0+ with UTF8MB4 encoding
2. **Static files**: Use S3 or similar (WhiteNoise for Nginx)
3. **Secrets**: Use GitHub Secrets for CI/CD, environment variables for runtime
4. **Logging**: Structured logs to stdout (for containerized deployment)
5. **Backups**: Back up all tenant data together (shared schema advantage)
6. **Migrations**: Test migrations in staging before production

## Common Patterns

### Filtering by Tenant + User Role

```python
# Admin views everything in their tenant
# Residents see only their own data

from apps.core.models import TenantUser

tenant_user = TenantUser.objects.filter(
    user=request.user,
    tenant=request.current_tenant
).first()

if tenant_user.role == 'resident':
    queryset = queryset.filter(assigned_to=request.user)
```

### Accessing User's Role in Template

```html
{% if request.user.tenant_assignments.first.role == 'complex_admin' %}
    <a href="#">Manage Complex</a>
{% endif %}
```

### Creating Related Objects

```python
# Always pass tenant when creating
task = Task.objects.create(
    tenant=request.current_tenant,  # Never forget this!
    title="...",
    created_by=request.user,
)
```

## Next Steps

1. **API.md** - Detailed endpoint documentation with examples
2. **TESTING.md** - Test writing patterns
3. **DEPLOYMENT.md** - Production deployment guide

# SPRV Next Gen - Developer Onboarding

Welcome to SPRV Next Gen! This guide will get you productive quickly.

## 30-Minute Quick Start

### Step 1: Set Up Development Environment (10 min)

```bash
# Clone the repository (if not already done)
cd /path/to/AICode01

# Copy environment file
cp .env.example .env

# Start with Docker (easiest)
docker-compose up -d

# Wait for mariadb to be ready (~15 seconds)
# Check health with: docker-compose exsudo docker-compose down
sudo docker-compose build --no-cache
sudo docker-compose upec mariadb mariadbadmin ping

# Create superuser
docker-compose exec web python manage.py createsuperuser
# Email: admin@sprv.co.za
# Password: YourPassword123!
```

### Step 2: Explore the Application (10 min)

1. **API Documentation**: http://localhost:8000/api/docs/
   - Click "Try it out" on endpoints
   - Use Swagger UI to test API

2. **Django Admin**: http://localhost:8000/admin/
   - Log in with your superuser credentials
   - View Tenants, Users, Residents, Tasks, Events

3. **Test the API**:
   ```bash
   # Login
   curl -X POST http://localhost:8000/api/auth/login/ \
     -H "Content-Type: application/json" \
     -d '{"email":"admin@sprv.co.za","password":"YourPassword123!"}'

   # Copy the "access" token and use it:
   curl -X GET http://localhost:8000/api/residents/ \
     -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
   ```

### Step 3: Create Test Data (10 min)

```bash
docker-compose exec web python manage.py shell
```

```python
from apps.core.models import Tenant, TenantUser
from apps.auth.models import User
from apps.residents.models import Resident
from datetime import date

# Get your admin user
admin = User.objects.filter(email="admin@sprv.co.za").first()

# Create a test tenant
tenant = Tenant.objects.create(
    name="Settlers Park",
    code="settlers-park",
    timezone="Africa/Johannesburg"
)

# Assign yourself to it
TenantUser.objects.create(
    user=admin,
    tenant=tenant,
    role="complex_admin"
)

# Create test residents
for i in range(3):
    Resident.objects.create(
        tenant=tenant,
        first_name=f"John{i}",
        last_name=f"Doe{i}",
        apartment_unit=f"Unit {i+1}",
        move_in_date=date(2024, 1, 1),
        status="active"
    )

print("Test data created!")
exit()
```

Now test: http://localhost:8000/api/residents/

## Code Navigation

### Understanding the Codebase

**Entry Points to Understand First:**

1. **Authentication Flow**
   ```
   apps/auth/views.py::login_view()
   ↓
   rest_framework_simplejwt (generates tokens)
   ↓
   apps/core/middleware.py::TenantMiddleware (extracts tenant from token)
   ```

2. **Multi-Tenancy**
   ```
   Request arrives
   ↓
   TenantMiddleware extracts tenant from JWT
   ↓
   request.current_tenant set
   ↓
   View filters: Resident.objects.filter(tenant=request.current_tenant)
   ↓
   Resident can only see their complex's data
   ```

3. **Creating a Feature**
   ```
   1. Add model in apps/X/models.py (include tenant FK!)
   2. Create serializers in apps/X/serializers.py
   3. Create viewset in apps/X/views.py (filter by tenant!)
   4. Add URL in apps/X/urls.py
   5. Register URL in config/urls.py
   6. Write tests in tests/
   ```

### Key Files to Know

```
apps/core/
├── models.py              ← Tenant, TenantUser (start here!)
├── middleware.py          ← How tenant isolation works
└── permissions.py         ← Role-based access control

apps/auth/
├── models.py              ← Custom User model
├── views.py               ← Login/logout endpoints
└── serializers.py         ← User serialization

apps/residents/
├── models.py              ← Resident, ResidentContact
├── views.py               ← Resident CRUD + CSV import
└── serializers.py         ← Different serializers for list/detail

config/
├── urls.py                ← Main URL router
├── settings/base.py       ← Shared Django settings
├── settings/local.py      ← Development overrides
└── settings/production.py ← Production settings

tests/
├── conftest.py            ← Factories and fixtures (pytest)
└── utils.py               ← Base test classes
```

## Common Development Tasks

### Task 1: Add a New Field to Resident

**Goal**: Add `notes` field to Resident model

**Steps**:

1. **Edit the model**:
   ```bash
   # Edit apps/residents/models.py
   ```
   ```python
   class Resident(models.Model):
       # ... existing fields
       notes = models.TextField(blank=True, null=True)  # Add this
   ```

2. **Create migration**:
   ```bash
   docker-compose exec web python manage.py makemigrations residents
   ```

3. **Apply migration**:
   ```bash
   docker-compose exec web python manage.py migrate
   ```

4. **Update serializer**:
   ```bash
   # Edit apps/residents/serializers.py
   ```
   ```python
   class ResidentDetailSerializer(serializers.ModelSerializer):
       class Meta:
           model = Resident
           fields = [
               # ... existing
               'notes'  # Add this
           ]
   ```

5. **Test it**:
   ```bash
   docker-compose exec web pytest apps/residents/tests/ -v
   # Or test via API: GET /api/residents/1/
   ```

### Task 2: Add Permission Check

**Goal**: Only complex admins can delete residents

**Current code** in `apps/residents/views.py`:
```python
class ResidentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsTenantMember]
```

**Change to**:
```python
def destroy(self, request, *args, **kwargs):
    # Only admins can delete (archive)
    if not request.user.tenant_assignments.filter(
        tenant=request.current_tenant,
        role='complex_admin',
        is_active=True
    ).exists():
        return Response(
            {'detail': 'Only admins can archive residents'},
            status=status.HTTP_403_FORBIDDEN
        )
    return super().destroy(request, *args, **kwargs)
```

### Task 3: Fix a Bug in Resident List

**Scenario**: Residents list returns too many results

**Debug process**:

1. **Check the queryset**:
   ```python
   # In apps/residents/views.py
   def get_queryset(self):
       tenant = self.request.current_tenant
       print(f"Tenant: {tenant}")  # Debug
       queryset = Resident.objects.filter(tenant=tenant)
       print(f"Count: {queryset.count()}")  # Debug
       return queryset
   ```

2. **Check the middleware**:
   ```python
   # Add to views
   print(f"request.current_tenant: {request.current_tenant}")
   print(f"request.user_tenants: {request.user_tenants}")
   ```

3. **Check logs**:
   ```bash
   docker-compose logs web
   ```

4. **Query the database directly**:
   ```bash
   docker-compose exec web python manage.py shell
   ```
   ```python
   from apps.residents.models import Resident
   print(Resident.objects.all().count())
   print(Resident.objects.filter(tenant_id=1).count())
   ```

### Task 4: Write a Test

**Goal**: Test that residents see only their tenant's tasks

**Create** `tests/integration/test_tenant_isolation.py`:

```python
import pytest
from rest_framework import status
from tests.conftest import TaskFactory, TenantFactory, TenantUserFactory, UserFactory

@pytest.mark.django_db
def test_resident_only_sees_own_tenant_tasks(authenticated_client):
    """Resident should only see tasks from their tenant"""

    # Create two tenants
    tenant1 = TenantFactory(name="Settlers Park")
    tenant2 = TenantFactory(name="Sunset Gardens")

    # Create resident in tenant1
    resident = UserFactory(role='resident')
    TenantUserFactory(user=resident, tenant=tenant1, role='resident')

    # Create tasks in both tenants
    task1 = TaskFactory(tenant=tenant1, title="Task in Settlers Park")
    task2 = TaskFactory(tenant=tenant2, title="Task in Sunset Gardens")

    # Authenticate as resident
    authenticated_client.force_authenticate(user=resident)

    # This should fail - tenant2 isolation
    # (You'd need to adjust test to actually set current_tenant)

    # View tenant1 tasks - should work
    response = authenticated_client.get('/api/tasks/')
    assert response.status_code == status.HTTP_200_OK
    # Assert only task1 in results
```

## Testing Patterns

### Pattern 1: Test API Endpoint

```python
@pytest.mark.django_db
def test_create_resident(authenticated_client, tenant_with_users):
    """Test creating a resident"""
    data = {
        'first_name': 'John',
        'last_name': 'Doe',
        'apartment_unit': 'Unit 1',
        'move_in_date': '2024-01-01',
    }
    response = authenticated_client.post('/api/residents/', data)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data['first_name'] == 'John'
```

### Pattern 2: Test Permission Denied

```python
@pytest.mark.django_db
def test_resident_cannot_delete_resident(authenticated_client, tenant_with_users):
    """Residents shouldn't be able to delete"""
    resident = tenant_with_users['resident']
    authenticated_client.force_authenticate(user=resident)

    response = authenticated_client.delete(f'/api/residents/1/', {})
    assert response.status_code == status.HTTP_403_FORBIDDEN
```

### Pattern 3: Test Multi-Tenant Isolation

```python
@pytest.mark.django_db
def test_tenant_isolation(authenticated_client):
    """User from tenant1 shouldn't see tenant2 data"""
    # Create two tenants with separate data
    # Authenticate as user from tenant1
    # Try to access tenant2's resident
    # Should get 404 or empty list
```

## Running Tests

```bash
# All tests
docker-compose exec web pytest

# Specific file
docker-compose exec web pytest tests/integration/test_auth_flow.py

# With output
docker-compose exec web pytest -v

# With coverage
docker-compose exec web pytest --cov=apps

# Watch mode (needs pytest-watch)
docker-compose exec web pytest-watch
```

## Common Issues

### "ModuleNotFoundError: No module named 'apps.X'"

```bash
# Ensure you added the app to INSTALLED_APPS in settings/base.py
# Restart container
docker-compose restart web
```

### "Tenant does not exist"

```bash
# You need to set request.current_tenant
# This is done by TenantMiddleware automatically from JWT token
# Make sure you're logged in with a user assigned to a tenant
```

### Tests failing with "No such table"

```bash
# Migrations not run
docker-compose exec web python manage.py migrate
docker-compose exec web pytest
```

### "Permission denied" on everything

```bash
# Check user has TenantUser assignment
from apps.core.models import TenantUser
TenantUser.objects.filter(user=your_user).exists()  # Should be True
```

## Code Style & Standards

```bash
# Format code
docker-compose exec web black apps tests

# Sort imports
docker-compose exec web isort apps tests

# Lint
docker-compose exec web flake8 apps --max-line-length=120 --exclude=migrations
```

## Useful Django/DRF Commands

```bash
# Interactive shell
docker-compose exec web python manage.py shell

# Create new app (rare - we have them)
docker-compose exec web python manage.py startapp myapp

# Show current migrations
docker-compose exec web python manage.py showmigrations

# Check for issues
docker-compose exec web python manage.py check

# Export data
docker-compose exec web python manage.py dumpdata > backup.json

# Import data
docker-compose exec web python manage.py loaddata backup.json
```

## Getting Help

1. **Check existing code**: Look at similar features in the codebase
2. **Read Django docs**: https://docs.djangoproject.com/
3. **Read DRF docs**: https://www.django-rest-framework.org/
4. **Check tests**: `tests/` folder has working examples
5. **Ask in Issues**: GitHub issues for architecture questions

## Next Steps After 30 Minutes

1. ✅ Done: Development environment working
2. ✅ Done: Can navigate the codebase
3. ✅ Done: Understand multi-tenancy pattern
4. **Next**: Implement your first feature (add new field, new endpoint, etc.)
5. **Then**: Fix a bug from GitHub Issues
6. **Finally**: Write tests for your changes

## Success Criteria

You're ready to develop when:

- [ ] `docker-compose up` works without errors
- [ ] Can view API docs at http://localhost:8000/api/docs/
- [ ] Can create test data via Django shell
- [ ] Can run `pytest` successfully
- [ ] Understand multi-tenancy pattern (request.current_tenant)
- [ ] Can find where code lives (models/views/tests)
- [ ] Can explain why Resident model has `tenant_id` FK

Good luck! 🚀

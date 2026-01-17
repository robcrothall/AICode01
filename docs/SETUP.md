# SPRV Next Gen - Setup Guide

Quick start guide for setting up the development environment.

## Prerequisites

- Python 3.11+
- Docker & Docker Compose (for containerized setup)
- mariadb 8.0+ (if running without Docker)
- Git

## Quick Start (Docker)

### 1. Clone and Navigate to Project

```bash
cd /path/to/AICode01
```

### 2. Create Environment File

```bash
cp .env.example .env
# Edit .env if needed
```

### 3. Run Docker Compose

```bash
docker-compose up -d
```

This will:
- Start mariadb database
- Start Redis cache
- Build and start Django application
- Run migrations automatically
- Available at: http://localhost:8000

### 4. Create Super Admin User

```bash
docker-compose exec web python manage.py createsuperuser
```

### 5. Access the Application

- **Django Admin**: http://localhost:8000/admin/
- **API Docs**: http://localhost:8000/api/docs/
- **API ReDoc**: http://localhost:8000/api/redoc/

### 6. Run Tests

```bash
docker-compose exec web pytest
```

## Local Development (Without Docker)

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 3. Create Environment File

```bash
cp .env.example .env
# Edit .env with your local database settings
```

### 4. Setup Database

For local mariadb:

```bash
# Create database
mariadb -u root -p
> CREATE DATABASE sprv_ng CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
> EXIT;
```

For SQLite (easier for development):
```bash
# Just update .env to use SQLite (default in local.py)
```

### 5. Run Migrations

```bash
python manage.py migrate
```

### 6. Create Super Admin

```bash
python manage.py createsuperuser
```

### 7. Run Development Server

```bash
python manage.py runserver
```

Available at: http://localhost:8000

## Common Development Tasks

### Create a New Tenant

```bash
python manage.py shell
```

```python
from apps.core.models import Tenant, TenantUser
from apps.auth.models import User

# Create tenant
tenant = Tenant.objects.create(
    name="Settlers Park",
    code="settlers-park",
    timezone="Africa/Johannesburg"
)

# Create admin user
admin = User.objects.create_user(
    username="admin@sprv.co.za",
    email="admin@sprv.co.za",
    password="SecurePassword123!",
    role="complex_admin"
)

# Assign to tenant
TenantUser.objects.create(
    user=admin,
    tenant=tenant,
    role="complex_admin"
)

print(f"Created tenant: {tenant.name}")
print(f"Admin user: {admin.email}")
```

### Import Residents from CSV

```bash
python manage.py shell
```

```python
import csv
from apps.core.models import Tenant
from apps.residents.models import Resident
from datetime import datetime

tenant = Tenant.objects.get(code="settlers-park")

with open('residents.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        Resident.objects.create(
            tenant=tenant,
            first_name=row['first_name'],
            last_name=row['last_name'],
            email=row.get('email', ''),
            phone=row.get('phone', ''),
            apartment_unit=row['apartment_unit'],
            move_in_date=datetime.strptime(row['move_in_date'], '%Y-%m-%d').date(),
            status='active'
        )

print("Residents imported successfully")
```

### Run Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=apps

# Specific test file
pytest tests/integration/test_auth_flow.py

# Specific test class
pytest tests/integration/test_auth_flow.py::TestAuthFlow

# Specific test method
pytest tests/integration/test_auth_flow.py::TestAuthFlow::test_login
```

### Check Code Quality

```bash
# Linting
flake8 apps --max-line-length=120 --exclude=migrations

# Format code
black apps

# Sort imports
isort apps
```

## Database Migrations

### Create New Migration

```bash
python manage.py makemigrations
```

### Apply Migrations

```bash
python manage.py migrate
```

### Check Migration Status

```bash
python manage.py showmigrations
```

## API Testing

### Login and Get Token

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@sprv.co.za",
    "password": "SecurePassword123!"
  }'
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": { ... }
}
```

### Use Access Token

```bash
curl -X GET http://localhost:8000/api/residents/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Refresh Token

```bash
curl -X POST http://localhost:8000/api/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "YOUR_REFRESH_TOKEN"
  }'
```

## Debugging

### Enable Debug Toolbar

Edit `.env`:
```
DEBUG=True
```

Access at: http://localhost:8000/__debug__/

### View SQL Queries

```python
from django.db import connection, reset_queries
from django.conf import settings

settings.DEBUG = True

# Your code here

from django.db import connection
for query in connection.queries:
    print(query['sql'])
```

### Check Middleware/Request

```python
# In your view
print(f"Current tenant: {request.current_tenant}")
print(f"User tenants: {request.user_tenants}")
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000
# Kill it
kill -9 <PID>
```

### Database Connection Errors

```bash
# Check mariadb is running
mariadb -u root -p -e "SELECT 1"

# Check database exists
mariadb -u root -p -e "SHOW DATABASES LIKE 'sprv_ng';"
```

### Migration Errors

```bash
# Reset all migrations (CAREFUL - only for development)
python manage.py migrate --zero apps

# Then re-migrate
python manage.py migrate
```

### Static Files Not Loading

```bash
python manage.py collectstatic --clear
```

## Environment Variables

Key environment variables (see `.env.example` for all):

```bash
DEBUG=True                              # Enable debug mode
DJANGO_ENV=local                        # Environment (local/staging/production)
DB_NAME=sprv_ng                         # Database name
DB_USER=root                            # Database user
DB_PASSWORD=localdevpassword            # Database password
DB_HOST=localhost                       # Database host
SECRET_KEY=dev-secret-key               # Django secret key
JWT_SECRET_KEY=dev-jwt-secret-key       # JWT secret key
CORS_ALLOWED_ORIGINS=http://localhost   # Allowed CORS origins
```

## Project Structure Quick Reference

```
sprv-ng/
├── config/              # Django settings
│   ├── settings/       # Environment-specific settings
│   ├── urls.py         # Main URL config
│   └── wsgi.py        # WSGI app
├── apps/
│   ├── core/          # Multi-tenancy models, middleware, permissions
│   ├── auth/          # User authentication, JWT
│   ├── residents/     # Resident management
│   ├── tasks/         # Task/Job management
│   └── calendar/      # Events and calendar
├── templates/         # Django templates
├── static/           # CSS, JavaScript, images
├── tests/            # Test suites
├── docs/             # Documentation
├── manage.py         # Django management script
├── requirements.txt  # Python dependencies
├── Dockerfile        # Container image
└── docker-compose.yml # Container orchestration
```

## Next Steps

1. **Read ARCHITECTURE.md** - Understand multi-tenancy design
2. **Read API.md** - API endpoint documentation
3. **Check tests/** - See example tests for patterns
4. **Read DEVELOPER_ONBOARDING.md** - More detailed development workflows

## Getting Help

- Check existing tests for examples
- Review Django REST Framework docs: https://www.django-rest-framework.org/
- Review Django docs: https://docs.djangoproject.com/
- Check GitHub Issues in the project repository

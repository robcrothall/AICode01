# SPRV Next Gen - README

Multi-tenant residential complex management platform built with Django + mariadb.

**Status**: MVP Development Phase

## Features (MVP)

- ✅ JWT-based authentication with role hierarchy
- ✅ Multi-tenant architecture (multiple complexes per instance)
- ✅ Resident/People management with PII encryption
- ✅ Task/Job management and assignment
- ✅ Calendar and event tracking
- ✅ Role-based access control (Super Admin/Complex Admin/Staff/Resident)
- ✅ RESTful API with Swagger documentation

## Tech Stack

- **Backend**: Django 4.2, Django REST Framework
- **Database**: mariadb 8.0+
- **Frontend**: Django templates + Tailwind CSS
- **Authentication**: JWT (djangorestframework-simplejwt)
- **API Docs**: DRF Spectacular (Swagger/OpenAPI)
- **Testing**: pytest + pytest-django
- **Containerization**: Docker + Docker Compose

## Quick Start

### Docker (Recommended)

```bash
# Clone and setup
git clone <repository>
cd sprv-ng
cp .env.example .env

# Start services
docker-compose up -d

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Access
# API: http://localhost:8000/api/docs/
# Admin: http://localhost:8000/admin/
```

### Local Setup

```bash
# Virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Setup database
cp .env.example .env
# Edit .env with your database settings
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

## Project Structure

```
sprv-ng/
├── apps/
│   ├── core/          # Multi-tenancy, middleware, permissions
│   ├── auth/          # User authentication
│   ├── residents/     # Resident management
│   ├── tasks/         # Task management
│   └── calendar/      # Events
├── config/            # Django settings
├── templates/         # HTML templates
├── static/           # CSS, JS
├── tests/            # Test suites
├── docs/             # Documentation
└── manage.py
```

## API Endpoints

### Authentication
- `POST /api/auth/login/` - Login with email/password
- `POST /api/auth/logout/` - Logout
- `GET /api/auth/me/` - Get current user
- `POST /api/auth/token/refresh/` - Refresh JWT token

### Residents
- `GET /api/residents/` - List residents
- `POST /api/residents/` - Create resident
- `GET /api/residents/{id}/` - Get resident details
- `PUT /api/residents/{id}/` - Update resident
- `DELETE /api/residents/{id}/` - Archive resident

### Tasks
- `GET /api/tasks/` - List tasks
- `POST /api/tasks/` - Create task
- `GET /api/tasks/{id}/` - Get task details
- `PUT /api/tasks/{id}/` - Update task
- `POST /api/tasks/{id}/mark_complete/` - Complete task

### Events
- `GET /api/events/` - List events
- `POST /api/events/` - Create event
- `GET /api/events/birthdays/` - Get upcoming birthdays
- `GET /api/events/by_month/` - Get events by month

**Full API documentation**: http://localhost:8000/api/docs/

## Testing

```bash
# All tests
pytest

# With coverage
pytest --cov=apps

# Specific test
pytest tests/integration/test_auth_flow.py::TestAuthFlow::test_login

# Watch mode
pytest-watch
```

## Development Commands

```bash
# Run migrations
python manage.py migrate

# Create migration
python manage.py makemigrations

# Run development server
python manage.py runserver

# Interactive shell
python manage.py shell

# Format code
black apps tests

# Lint code
flake8 apps --exclude=migrations
```

## Environment Variables

```bash
DEBUG=True                                    # Debug mode
DJANGO_ENV=local                              # Environment
DB_ENGINE=django.db.backends.mariadb            # Database engine
DB_NAME=sprv_ng                               # Database name
DB_USER=root                                  # Database user
DB_PASSWORD=localdevpassword                  # Database password
DB_HOST=localhost                             # Database host
JWT_SECRET_KEY=your-secret-key                # JWT secret
CORS_ALLOWED_ORIGINS=http://localhost:3000   # CORS origins
```

See `.env.example` for all options.

## Multi-Tenancy

SPRV uses **shared schema multi-tenancy**:

- Single mariadb database for all complexes
- `tenant_id` column on all data models
- TenantMiddleware automatically isolates data
- Users can belong to multiple complexes with different roles

**Key concept**:
```python
# Always filter by tenant!
Resident.objects.filter(tenant=request.current_tenant)
```

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for details.

## Documentation

- **[SETUP.md](docs/SETUP.md)** - Installation and setup guide
- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - Multi-tenancy design
- **[DEVELOPER_ONBOARDING.md](docs/DEVELOPER_ONBOARDING.md)** - Developer guide
- **[API.md](docs/API.md)** - API endpoint reference

## Roadmap (Phase 2+)

- [ ] Asset management
- [ ] Payment tracking
- [ ] Email notifications
- [ ] Advanced reporting
- [ ] Message board
- [ ] OAuth2 / SSO
- [ ] Mobile app
- [ ] Advanced analytics

## Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Write tests for your changes
3. Ensure tests pass: `pytest`
4. Format code: `black apps tests`
5. Create pull request

## License

[Your License Here]

## Support

- **Issues**: GitHub Issues
- **Docs**: Check docs/ folder
- **Email**: support@sprv.co.za

---

**Deployment Ready**: Includes Docker, CI/CD workflows, and production settings.

**Questions?** See [DEVELOPER_ONBOARDING.md](docs/DEVELOPER_ONBOARDING.md)

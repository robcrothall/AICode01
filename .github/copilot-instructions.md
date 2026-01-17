# SPRV.co.za Django Redevelopment

**SPRV Next Gen** is a modernized multi-tenant residential complex management platform built with Django + mariadb, replacing the legacy PHP system. Initial MVP focuses on authentication, resident/people management, and task/job tracking across multiple residential complexes.

## Project Status: Development Prompt & Initial Setup

## Architecture Overview

### Core Stack
- **Backend**: PHP 7.1+ procedural code
- **Database**: mariadb (PDO connections with prepared statements)
- **Frontend**: HTML/CSS/JavaScript (no modern framework)
- **Authentication**: Session-based with role/function logging

### Directory Structure
- **`inc/`** - Shared includes (config, functions, database connection, templates)
- **`page/`** - Request handlers for all features (CRUD operations follow `{entity}_{action}.php` pattern)
- **`view/`** - Static HTML/visualization assets
- **`templates/`** - Reusable HTML snippets and UI patterns
- **`sql/`** - Database schema and migration scripts
- **`Data/`**, **`css/`**, **`images/`** - Static assets
- **`conf/`**, **`setup/`** - Configuration and deployment scripts

### Key Files
- **`inc/config.php`** - Environment setup, requires authentication for all pages except login/logout/contact/index
- **`inc/functions.php`** (583 lines) - Core database query wrapper and UI helpers
- **`inc/constants.php`** - Database credentials and site constants (WEBSITE, DATABASE, SERVER, USERNAME, PASSWORD)
- **`index.php`** - Static landing page (HTML/CSS only, no PHP logic)

## Critical Patterns & Conventions

### Database & Query Layer
- **Function**: `query($sql, ...params)` - Variadic function accepting SQL + optional parameters for PDO prepared statements
- **Returns**: Array of associative arrays (results keyed by column name)
- **Location**: [inc/functions.php](inc/functions.php#L169)
- **Pattern**: Always use parameterized queries to prevent SQL injection
  ```php
  $rows = query("SELECT * FROM people WHERE id = ?", $id);
  $people_id = $rows[0]["people_id"];
  ```
- **Connection**: Static PDO handle created on first `query()` call, cached for session lifetime

### Authentication & Sessions
- Login required for all pages except: `login.php`, `logout.php`, `contact.php`, `index.php`
- **Session check**: See [inc/config.php](inc/config.php#L37-40) - redirects to `page/login.php` if `$_SESSION["id"]` empty
- **Logging**: All page requests logged to `function_log` table if authenticated (includes user_id, PHP_SELF, timestamp)
- **Cleanup**: Monthly cleanup deletes logs older than 12 months

### Page/Request Handler Pattern
- Pages in `page/` directory follow naming convention: `{entity}_{action}.php`
- Examples: `asset_add.php`, `calendar_edit.php`, `assphone_delete.php`
- Typical flow:
  1. Include `../inc/config.php` (enforces auth, sets up session)
  2. Handle POST/GET requests with form processing
  3. Call `query()` for database operations
  4. Render HTML inline or include template fragments
- No MVC framework—procedural PHP with embedded HTML

### Form Handling & UI Helpers
- Helper functions in [inc/functions.php](inc/functions.php#L85): `show_textarea()`, form rendering utilities
- Sensitive data encryption/decryption: `get_encrypted_text()` and `my_decrypt()` for handling encrypted columns
- HTML template patterns in `templates/` (e.g., `form_input.html`, `datalist.html`)

### Entity/Module Coverage
See `page/` directory for 150+ page files organized by entity:
- **People/Staff**: person_add/edit/list/delete, roles, occupations
- **Assets**: asset_add/edit/list/delete, asset types, asset phones/memberships
- **Calendar**: calendar_add/edit/list/delete, birthday tracking
- **Network/Access**: gate control (atthegate_get), building/network info
- **Admin**: database management, report generation, data extraction

## Developer Workflows

### Running Locally
- Deploy to PHP-enabled web server (IIS or Apache)
- Update credentials in [inc/constants.php](inc/constants.php#L11-17): DATABASE, SERVER, USERNAME, PASSWORD
- Site requires mariadb database `ondskyhu_sprv` with tables defined in `sql/` directory

### Database Setup
- Schema defined in `sql/` directory:
  - `people.sql`, `countries.sql`, `occupations.sql`, `roles.sql`
  - `payments.sql`, `logon_log.sql`, `function_log.sql`, `sql_log.sql`
- Full dump available: `ondskyhu_sprv.sql` (10.5MB)
- Run migrations: `migrate01.sql` contains historical schema changes

### Deployment
- Output files staged to `deliver/` directory (media/PDFs for distribution)
- Git repository: github.com/robcrothall/sprv (master branch)
- No build process—direct PHP execution

### Testing/Debugging
- Enable error reporting in [inc/config.php](inc/config.php#L18-19): `display_errors = true`, `error_reporting = E_ALL`
- Query logging available: `$_SESSION["final_sql"]` contains last prepared statement
- Function logging tracks user activity via `function_log` table

## Project-Specific Considerations

### Sensitive Data
- Encryption used for PII columns (see [inc/functions.php](inc/functions.php#L22) `get_encrypted_text()`)
- Encrypted column type: `sensitive_text` table with lookup to `sensitive_text_type`
- Decryption function: `my_decrypt()` (implementation in functions.php)

### Legacy Code
- Multiple dated file versions (e.g., `functions_20250104.php`, `asset_edit_20240922.php`)—check for active vs archived versions
- Old index files: `indexold160926.php`, `indexold210531.php` (archived, not in use)
- Backup handling: original database dump `ondskyhu_sprv.sql` available for restoration

### Integration Points
- External assets: Google Fonts (Roboto), external CSS/JS in templates
- Gate control system: `atthegate_get.php` integrates access control
- File management: Organized by type (images/, css/, assets/)

## Key Commands & Quick Reference

- **Database connection string**: `mariadb:dbname=ondskyhu_sprv;host=localhost`
- **Authentication entry point**: `page/login.php`
- **Main include setup**: Always `require "../inc/config.php"` as first line in page files
- **Parameterized query example**: `query("SELECT * FROM people WHERE created > ?", $start_date)`
- **Active user ID**: Accessible via `$_SESSION["id"]` after authentication

---

## SPRV Next Gen - Comprehensive Development Prompt

### Project Overview
Redevelop SPRV as a **multi-tenant Django + mariadb web application** replacing the legacy PHP system. The new platform enables Super-Admins to manage multiple residential complexes, with residents registered to one or more complexes. MVP covers authentication, resident/people management, and task/job tracking.

### Tech Stack
- **Backend**: Django 4.2+ with Django REST Framework (DRF) for APIs
- **Frontend**: Django templates + Tailwind CSS (responsive, mobile-first)
- **Database**: mariadb 8.0+ with shared schema + `tenant_id` column model
- **Authentication**: Django JWT (djangorestframework-simplejwt) + OAuth2 ready
- **Testing**: pytest + pytest-django for unit/integration tests
- **Containerization**: Docker + Docker Compose for dev/stage/prod
- **API Docs**: DRF Spectacular (Swagger/OpenAPI)

### Architecture Decisions

#### Multi-Tenancy Model
- **Shared Schema**: Single mariadb database with `tenant_id` column on all models
- **Tenant Isolation**: Middleware automatically filters querysets by logged-in user's tenant(s)
- **Advantages**: Simplified deployment, resource efficiency, easier backup/restore
- **Models affected**: Resident, Task/Job, Asset (where applicable), Event/Calendar data

#### Authentication & Authorization
- **JWT-based**: Access tokens (15min) + refresh tokens (7 days)
- **Role Hierarchy**:
  ```
  Super-Admin (system-wide, all complexes)
    └─ Complex Admin (single complex management)
         └─ Staff (limited permissions per complex)
              └─ Resident (view own profile, assigned tasks)
  ```
- **Tenant Assignment**: Users linked to Tenant model (residential complex); admins manage per-tenant permissions

### Database Schema (Inferred from SPRV + Multi-Tenancy)

```
Tenant (NEW - replaces "Village" concept)
  ├─ id (PK)
  ├─ name (e.g., "Settlers Park", "Sunset Gardens")
  ├─ code (unique slug)
  ├─ timezone
  ├─ created_at, updated_at

User (Enhanced)
  ├─ id (PK)
  ├─ email (unique)
  ├─ username
  ├─ password_hash
  ├─ is_active
  ├─ role (super_admin, complex_admin, staff, resident)
  ├─ created_at, updated_at
  ├─ (no tenant_id; instead: TenantUser M2M)

TenantUser (NEW - M2M junction)
  ├─ id (PK)
  ├─ user (FK)
  ├─ tenant (FK)
  ├─ role (complex_admin, staff, resident override)
  ├─ is_active

Resident (From people.sql)
  ├─ id (PK)
  ├─ tenant_id (FK - shared schema)
  ├─ first_name
  ├─ last_name
  ├─ email (nullable)
  ├─ phone
  ├─ date_of_birth
  ├─ apartment_unit
  ├─ move_in_date
  ├─ move_out_date (nullable)
  ├─ status (active, inactive, deceased)
  ├─ emergency_contact
  ├─ encrypted_ssn (PII - see encryption below)
  ├─ created_at, updated_at

Task/Job (NEW module)
  ├─ id (PK)
  ├─ tenant_id (FK)
  ├─ title
  ├─ description
  ├─ assigned_to (FK → User/Resident, nullable)
  ├─ created_by (FK → User)
  ├─ status (pending, in_progress, completed, cancelled)
  ├─ priority (low, medium, high, urgent)
  ├─ due_date
  ├─ completed_at (nullable)
  ├─ created_at, updated_at

Event/Calendar (From calendar.sql)
  ├─ id (PK)
  ├─ tenant_id (FK)
  ├─ title
  ├─ description
  ├─ event_date
  ├─ start_time
  ├─ end_time
  ├─ created_by (FK → User)
  ├─ is_birthday (boolean)
  ├─ related_resident (FK → Resident, nullable)
  ├─ created_at, updated_at

AuditLog (NEW - for compliance)
  ├─ id (PK)
  ├─ tenant_id (FK)
  ├─ user_id (FK)
  ├─ action (created, updated, deleted, accessed)
  ├─ model_name
  ├─ object_id
  ├─ changes (JSON - field differences)
  ├─ timestamp
```

### Project Structure

```
sprv-ng/
├── manage.py
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── .dockerignore
├── pytest.ini
│
├── config/                    # Django settings
│   ├── __init__.py
│   ├── settings.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py           # Shared settings
│   │   ├── local.py          # Dev settings
│   │   ├── staging.py        # Staging settings
│   │   └── production.py     # Prod settings
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── apps/
│   ├── __init__.py
│   ├── core/                 # Multi-tenancy, middleware, base models
│   │   ├── migrations/
│   │   ├── models.py         # Tenant, TenantUser, AuditLog
│   │   ├── middleware.py     # TenantMiddleware (filters querysets)
│   │   ├── permissions.py    # TenantPermission, RoleBasedPermission
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       ├── test_middleware.py
│   │       └── test_permissions.py
│   │
│   ├── auth/                 # JWT, OAuth, user authentication
│   │   ├── migrations/
│   │   ├── models.py         # User model (custom AbstractUser)
│   │   ├── serializers.py    # Login, token refresh, user detail
│   │   ├── views.py          # Login, logout, token endpoints
│   │   ├── urls.py
│   │   ├── authentication.py # Custom JWT auth class
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_auth.py
│   │       ├── test_tokens.py
│   │       └── test_login.py
│   │
│   ├── residents/            # People/Resident management
│   │   ├── migrations/
│   │   ├── models.py         # Resident, ResidentContact
│   │   ├── serializers.py    # ResidentSerializer, ResidentListSerializer
│   │   ├── views.py          # ResidentViewSet (CRUD + filtering)
│   │   ├── urls.py
│   │   ├── filters.py        # Search, status filtering
│   │   ├── services.py       # Business logic (encryption/decryption)
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       ├── test_views.py
│   │       └── test_services.py
│   │
│   ├── tasks/                # Task/Job management
│   │   ├── migrations/
│   │   ├── models.py         # Task, TaskComment
│   │   ├── serializers.py
│   │   ├── views.py          # TaskViewSet (assignment, status updates)
│   │   ├── urls.py
│   │   ├── filters.py        # Priority, status, due date filtering
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       └── test_views.py
│   │
│   ├── calendar/             # Events and calendar
│   │   ├── migrations/
│   │   ├── models.py         # Event
│   │   ├── serializers.py
│   │   ├── views.py          # EventViewSet, birthday list
│   │   ├── urls.py
│   │   └── tests/
│   │
│   └── api/                  # API root, documentation
│       ├── urls.py           # API v1 endpoint aggregator
│       └── schema.py         # DRF Spectacular config
│
├── static/                   # CSS, JS, images
│   ├── css/
│   │   ├── tailwind.css
│   │   └── base.css
│   └── js/
│       └── base.js
│
├── templates/
│   ├── base.html             # Base layout (Tailwind)
│   ├── auth/
│   │   ├── login.html
│   │   ├── register.html
│   │   └── logout.html
│   ├── dashboard/
│   │   ├── super_admin.html  # Super-admin complex management
│   │   ├── complex_admin.html
│   │   └── resident.html
│   ├── residents/
│   │   ├── list.html
│   │   ├── detail.html
│   │   └── form.html
│   ├── tasks/
│   │   ├── list.html
│   │   ├── detail.html
│   │   └── form.html
│   ├── calendar/
│   │   ├── calendar.html
│   │   └── event_list.html
│   └── components/
│       ├── navbar.html
│       ├── sidebar.html
│       └── pagination.html
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Shared pytest fixtures
│   ├── factories.py          # Factory Boy model factories
│   ├── utils.py              # Test helpers
│   └── integration/
│       ├── __init__.py
│       ├── test_auth_flow.py
│       ├── test_tenant_isolation.py
│       └── test_multi_tenant.py
│
├── docs/
│   ├── README.md
│   ├── SETUP.md
│   ├── API.md                # API endpoint documentation
│   ├── ARCHITECTURE.md       # Multi-tenancy design
│   ├── TESTING.md
│   ├── DEPLOYMENT.md
│   └── DEVELOPER_ONBOARDING.md
│
├── migrations/               # If using centralized migrations
└── .github/
    └── workflows/
        ├── tests.yml         # Run tests on push
        └── deploy.yml        # Deploy to staging/prod
```

### Core Specifications

#### 1. Authentication Flow (MVP)
- **Register**: Super-admin creates Complex Admins (email-based)
- **Tenant Creation**: Super-admin creates Tenant (complex) with admin assignment
- **Resident Import**: Complex Admin bulk-imports residents from CSV
- **Login**: Email + password → JWT access/refresh tokens
- **Permissions**: Role-based access control (RBAC) with DRF permission classes

#### 2. Multi-Tenancy Implementation
- **TenantMiddleware**: Extract tenant from request (JWT token user → tenant(s)) or subdomain
- **Query Filtering**: All views must use `filter(tenant=current_tenant)`
- **Tenant Context Manager**: `with tenant_context(tenant_id): ...` for background tasks
- **Admin Interface**: Per-tenant filtering in Django admin

#### 3. Resident Management (MVP)
- **CRUD**: Create, list, detail, update (delete disabled - archived instead)
- **Fields**: Name, contact, apartment, move dates, status, encrypted PII (SSN)
- **Search**: By name, apartment, phone
- **Import**: CSV bulk import with validation
- **Status Lifecycle**: Active → Inactive → Archived

#### 4. Task Management (MVP)
- **CRUD**: Create (by staff/admin), assign, update status, close
- **Assignment**: To resident or staff member
- **Statuses**: Pending → In Progress → Completed/Cancelled
- **Filtering**: By status, priority, due date, assigned_to
- **Notifications**: Email when task assigned/updated (Phase 2)

#### 5. Dashboard & UI
- **Super-Admin Dashboard**: Complex list, user stats, audit trail
- **Complex Admin Dashboard**: Resident count, pending tasks, recent events
- **Resident Dashboard**: Assigned tasks, calendar events, profile
- **Navigation**: Role-based sidebar (different menus per role)
- **Responsive**: Mobile-first Tailwind CSS (breakpoints: sm, md, lg, xl)

#### 6. Security & Encryption
- **PII Encryption**: Django-fernet for SSN/sensitive fields at rest
- **API Security**: CORS configured for frontend origin only
- **Rate Limiting**: django-ratelimit for auth endpoints
- **CSRF Protection**: Django middleware enabled
- **Password Requirements**: 12+ chars, complexity validation

#### 7. Environments (Dev/Stage/Prod)
- **Docker Compose**: Services (Django app, mariadb, Redis for caching)
- **Settings by Environment**: `DJANGO_ENV` variable switches settings modules
- **Database**: Separate mariadb instance per environment
- **Secret Management**: `.env` files (dev) → GitHub Secrets (CI/CD)
- **Logging**: Structured logs to stdout (containerized)

#### 8. Testing Strategy
- **Unit Tests**: Models, serializers, services (pytest)
- **Integration Tests**: API endpoints, auth flow, tenant isolation
- **Fixtures**: Factory Boy for realistic test data
- **Coverage**: Aim for 80%+ on core apps
- **CI/CD**: GitHub Actions run tests on PR

#### 9. Documentation
- **SETUP.md**: Local dev environment, Docker, database seed
- **API.md**: Swagger/OpenAPI docs (auto-generated by Spectacular)
- **ARCHITECTURE.md**: Multi-tenancy design, data model diagram
- **DEVELOPER_ONBOARDING.md**: Project walkthrough, common tasks, debug tips
- **README.md**: Quick start, features overview

### MVP Features Checklist
- [ ] User model with role hierarchy
- [ ] JWT authentication + token endpoints
- [ ] Tenant model + multi-tenancy middleware
- [ ] TenantUser M2M for role assignment
- [ ] Resident CRUD + CSV import
- [ ] Task CRUD + assignment
- [ ] Event/Calendar (basic list + detail)
- [ ] Django admin configured for tenant filtering
- [ ] API endpoints with DRF
- [ ] Unit + integration tests
- [ ] Docker setup
- [ ] Responsive UI templates with Tailwind
- [ ] Developer onboarding documentation

### Phase 2 (Post-MVP)
- Asset management (from original SPRV)
- Payments tracking
- Email notifications
- OAuth2 (Google, Microsoft SSO)
- Advanced reporting/dashboards
- Audit trail UI
- Message/communication board

---

## Legacy SPRV System Reference (For Porting Context)

**SPRV** was a retirement village intranet built on PHP + mariadb for Settlers Park Retirement Village (sprv.co.za).

### Original Architecture Notes
- **Backend**: PHP 7.1+ procedural code
- **Database**: mariadb (PDO connections with prepared statements)
- **Frontend**: HTML/CSS/JavaScript (no modern framework)
- **Authentication**: Session-based with role/function logging

### Original Directory Structure
- **`inc/`** - Shared includes (config, functions, database connection, templates)
- **`page/`** - Request handlers for all features (CRUD operations follow `{entity}_{action}.php` pattern)
- **`view/`** - Static HTML/visualization assets
- **`templates/`** - Reusable HTML snippets and UI patterns
- **`sql/`** - Database schema and migration scripts

### Key Legacy Files (Reference)
- **`inc/config.php`** - Environment setup, authentication requirements
- **`inc/functions.php`** (583 lines) - Core database query wrapper and UI helpers
- **`inc/constants.php`** - Database credentials and site constants
- **`page/` directory** - 150+ page files organized by entity (people, assets, calendar, etc.)

**Note for AI agents**: Refer to the legacy codebase for business logic patterns and data relationships, but implement following Django best practices (models, views, serializers, permissions) rather than porting PHP code directly.

# SPRV Next Gen - First-Time Setup Checklist

Use this checklist to get your development environment running.

## ✅ Pre-requisites Check

- [✅ ] Python 3.11+ installed: `python --version`
- [x] Docker & Docker Compose installed: `docker --version`
- [x] Git installed: `git --version`
- [x] At least 2GB free disk space
- [x] Internet connection for downloading dependencies

## ✅ Step 1: Clone/Navigate to Project (2 min)

```bash
cd /home/rob/Dev/AICode01
```

- [x] Directory exists and contains Django project files
- [x] Can see `manage.py` file
- [x] Can see `docker-compose.yml` file

## ✅ Step 2: Environment Setup (2 min)

```bash
# Copy environment template
cp .env.example .env

# View what you copied
cat .env
```

- [x] `.env` file created in project root
- [ ] Contains database configuration
- [ ] Contains JWT secret keys

## ✅ Step 3: Start Docker Services (3 min)

```bash
# Start all services
docker-compose up -d

# Wait ~15 seconds for mariadb to start
sleep 15

# Check services are running
docker-compose ps
```

Expected output: 3 services running (mariadb, redis, web)

- [ ] All 3 containers show "Up"
- [ ] mariadb has "healthy" status
- [ ] No error messages in `docker-compose logs`

## ✅ Step 4: Run Database Migrations (2 min)

```bash
docker-compose exec web python manage.py migrate
```

- [ ] Migrations run without errors
- [ ] Output shows "Running migrations for..." for each app
- [ ] Ends with "OK" message

## ✅ Step 5: Create Superuser (2 min)

```bash
docker-compose exec web python manage.py createsuperuser
```

When prompted:
- Email: `admin@sprv.co.za`
- Password: `YourPassword123!` (12+ chars required)
- Other fields: press Enter to skip

- [ ] Superuser created successfully
- [ ] Message confirms "Superuser created successfully"

## ✅ Step 6: Verify Application (3 min)

Open these URLs in your browser:

1. **API Documentation**: http://localhost:8000/api/docs/
   - [ ] Swagger UI loads
   - [ ] Can see list of endpoints

2. **Django Admin**: http://localhost:8000/admin/
   - [ ] Login with `admin@sprv.co.za` / `YourPassword123!`
   - [ ] Can see "Tenants", "Users", "Residents", "Tasks", "Events"

3. **ReDoc**: http://localhost:8000/api/redoc/
   - [ ] Alternative API documentation loads

## ✅ Step 7: Test API (3 min)

### In Terminal:

```bash
# Login to get JWT token
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@sprv.co.za",
    "password": "YourPassword123!"
  }'
```

- [ ] Response includes `access` token (long string)
- [ ] Response includes `user` object with email

### Copy the access token and test an endpoint:

```bash
curl -X GET http://localhost:8000/api/auth/me/ \
  -H "Authorization: Bearer PASTE_ACCESS_TOKEN_HERE"
```

- [ ] Response shows your user info
- [ ] Status code is 200 (success)

## ✅ Step 8: Create Test Data (3 min)

```bash
docker-compose exec web python manage.py shell
```

Then in the Python shell:

```python
from apps.core.models import Tenant, TenantUser
from apps.auth.models import User

# Get your admin user
admin = User.objects.get(email="admin@sprv.co.za")

# Create a test tenant
tenant = Tenant.objects.create(
    name="Settlers Park",
    code="settlers-park",
)

# Assign yourself to it
TenantUser.objects.create(
    user=admin,
    tenant=tenant,
    role="complex_admin"
)

print("✓ Test data created!")
print(f"Tenant: {tenant.name}")
print(f"Your role: complex_admin")
exit()
```

- [ ] Test data created successfully
- [ ] Print statements show confirmation

## ✅ Step 9: Test Full Flow (2 min)

1. Go to http://localhost:8000/api/docs/
2. Click on `/api/residents/` → "Try it out"
3. Click "Execute"

- [ ] Response code is 200
- [ ] You see an empty list (no residents yet)
- [ ] No errors in response

## ✅ Step 10: Run Tests (3 min)

```bash
docker-compose exec web pytest --co -q
```

This just shows what tests exist (no errors expected)

- [ ] Output shows test discovery
- [ ] No errors about missing modules

```bash
docker-compose exec web pytest -x
```

This runs actual tests (may take 30-60 seconds)

- [ ] Tests complete without errors
- [ ] Final output shows "passed"

## ✅ Step 11: Explore the Codebase (5 min)

Open `docs/DEVELOPER_ONBOARDING.md` in your editor:

```bash
cat docs/DEVELOPER_ONBOARDING.md | head -50
```

- [ ] Documentation opens in editor
- [ ] Can see setup instructions and patterns

## ✅ Step 12: Check Project Structure (2 min)

```bash
# View main directories
ls -la

# View apps
ls -la apps/

# View docs
ls -la docs/
```

- [ ] See `apps/` directory with subdirectories
- [ ] See `docs/` directory with markdown files
- [ ] See `Dockerfile` and `docker-compose.yml`
- [ ] See `manage.py`

---

## 🎉 You're Ready!

If all checkboxes above are checked, you have:

✅ Django application running
✅ Database configured
✅ API documented and accessible
✅ Tests passing
✅ Test data created
✅ Access to comprehensive documentation

## 📚 Next Actions

1. **Read Documentation**:
   ```bash
   cat docs/SETUP.md              # Detailed setup guide
   cat docs/ARCHITECTURE.md       # How multi-tenancy works
   cat docs/DEVELOPER_ONBOARDING.md  # Development tasks
   ```

2. **Try API Endpoints**:
   - Visit http://localhost:8000/api/docs/
   - Click on endpoints and "Try it out"
   - Test with your access token

3. **Create More Test Data**:
   ```bash
   docker-compose exec web python manage.py shell
   # Commands from DEVELOPER_ONBOARDING.md
   ```

4. **Make Your First Change**:
   - Edit a file in `apps/residents/`
   - Run tests: `docker-compose exec web pytest`
   - See changes reflected in API

5. **Get Help**:
   - Check existing code in similar apps
   - Read Django docs: https://docs.djangoproject.com/
   - Read DRF docs: https://www.django-rest-framework.org/

---

## 🆘 Troubleshooting

### Services won't start
```bash
docker-compose down -v      # Remove everything
docker-compose up -d        # Start fresh
```

### Port 8000 already in use
```bash
lsof -i :8000              # Find what's using it
kill -9 <PID>              # Kill it
docker-compose restart web # Restart web service
```

### Database connection error
```bash
docker-compose logs mariadb   # Check mariadb logs
docker-compose exec mariadb mariadbadmin ping -h localhost
```

### Tests fail with "No such table"
```bash
docker-compose exec web python manage.py migrate
docker-compose exec web pytest
```

### Python package not found
```bash
docker-compose exec web pip install -r requirements.txt
docker-compose restart web
```

---

## ✨ Pro Tips

1. **Keep Docker logs open**:
   ```bash
   docker-compose logs -f web
   ```
   Shows what's happening in real-time

2. **Use shell for quick queries**:
   ```bash
   docker-compose exec web python manage.py shell
   # Interactive Python with Django loaded
   ```

3. **Check database directly**:
   ```bash
   docker-compose exec mariadb mariadb -u root -p sprv_ng
   # password: localdevpassword (from .env)
   ```

4. **Format code before committing**:
   ```bash
   docker-compose exec web black apps
   docker-compose exec web isort apps
   ```

5. **Always run tests before pushing**:
   ```bash
   docker-compose exec web pytest
   ```

---

## ⏱️ Expected Times

| Task | Time |
|------|------|
| Pre-requisites check | 1 min |
| Clone/navigate | 1 min |
| Environment setup | 2 min |
| Start Docker | 3 min |
| Migrations | 2 min |
| Create superuser | 2 min |
| Verify application | 3 min |
| Test API | 3 min |
| Create test data | 3 min |
| Full flow test | 2 min |
| Run tests | 3 min |
| Explore codebase | 5 min |
| Check structure | 2 min |
| **TOTAL** | **~32 minutes** |

---

## ✅ Completion Confirmation

When you're done, you should be able to:

- [ ] Start the application: `docker-compose up -d`
- [ ] Access API docs: http://localhost:8000/api/docs/
- [ ] Login with your credentials
- [ ] Make API calls with JWT token
- [ ] Run tests successfully: `pytest`
- [ ] Find code in the apps/ directory
- [ ] Understand multi-tenancy pattern (from ARCHITECTURE.md)
- [ ] Know where to add new features
- [ ] Know how to write tests

**When all ✅, you're ready to develop!**

Good luck! 🚀

"""Pytest configuration and shared fixtures"""
import os
import django
from django.conf import settings
from factory.django import DjangoModelFactory
from faker import Faker
import pytest

fake = Faker()


# ==================== Factories ====================

class UserFactory(DjangoModelFactory):
    """Factory for creating test users"""
    class Meta:
        model = 'auth.User'

    email = factory.Sequence(lambda n: f'user{n}@example.com')
    username = factory.Sequence(lambda n: f'user{n}')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    password = 'testpass123456!'  # Min 12 chars
    is_active = True
    role = 'resident'

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        """Override the default _create to set password properly"""
        password = kwargs.pop('password', None)
        obj = model_class(*args, **kwargs)
        if password:
            obj.set_password(password)
        obj.save()
        return obj


class TenantFactory(DjangoModelFactory):
    """Factory for creating test tenants"""
    class Meta:
        model = 'core.Tenant'

    name = factory.Faker('company')
    code = factory.Sequence(lambda n: f'complex{n}')
    description = factory.Faker('text')
    timezone = 'Africa/Johannesburg'
    is_active = True


class TenantUserFactory(DjangoModelFactory):
    """Factory for creating test tenant assignments"""
    class Meta:
        model = 'core.TenantUser'

    user = factory.SubFactory(UserFactory)
    tenant = factory.SubFactory(TenantFactory)
    role = 'resident'
    is_active = True


class ResidentFactory(DjangoModelFactory):
    """Factory for creating test residents"""
    class Meta:
        model = 'residents.Resident'

    tenant = factory.SubFactory(TenantFactory)
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    email = factory.Faker('email')
    phone = factory.Faker('phone_number')
    date_of_birth = factory.Faker('date_of_birth')
    apartment_unit = factory.Sequence(lambda n: f'Unit {n}')
    move_in_date = factory.Faker('date')
    status = 'active'
    emergency_contact = factory.Faker('name')
    emergency_phone = factory.Faker('phone_number')


class TaskFactory(DjangoModelFactory):
    """Factory for creating test tasks"""
    class Meta:
        model = 'tasks.Task'

    tenant = factory.SubFactory(TenantFactory)
    title = factory.Faker('sentence')
    description = factory.Faker('text')
    status = 'pending'
    priority = 'medium'
    assigned_to = factory.SubFactory(UserFactory)
    created_by = factory.SubFactory(UserFactory)
    due_date = factory.Faker('future_date')


class EventFactory(DjangoModelFactory):
    """Factory for creating test events"""
    class Meta:
        model = 'calendar.Event'

    tenant = factory.SubFactory(TenantFactory)
    title = factory.Faker('sentence')
    description = factory.Faker('text')
    event_date = factory.Faker('future_date')
    start_time = factory.Faker('time')
    created_by = factory.SubFactory(UserFactory)
    is_birthday = False


# ==================== Pytest Fixtures ====================

@pytest.fixture
def user(db):
    """Create a test user"""
    return UserFactory()


@pytest.fixture
def admin_user(db):
    """Create a test admin user"""
    user = UserFactory(role='complex_admin')
    return user


@pytest.fixture
def super_admin_user(db):
    """Create a test super admin user"""
    user = UserFactory(role='super_admin')
    return user


@pytest.fixture
def tenant(db):
    """Create a test tenant"""
    return TenantFactory()


@pytest.fixture
def tenant_with_users(db):
    """Create a tenant with assigned users"""
    tenant = TenantFactory()
    admin = UserFactory(role='complex_admin')
    resident = UserFactory(role='resident')

    TenantUserFactory(user=admin, tenant=tenant, role='complex_admin')
    TenantUserFactory(user=resident, tenant=tenant, role='resident')

    return {
        'tenant': tenant,
        'admin': admin,
        'resident': resident,
    }


@pytest.fixture
def resident(db, tenant):
    """Create a test resident"""
    return ResidentFactory(tenant=tenant)


@pytest.fixture
def task(db, tenant):
    """Create a test task"""
    return TaskFactory(tenant=tenant)


@pytest.fixture
def event(db, tenant):
    """Create a test event"""
    return EventFactory(tenant=tenant)


@pytest.fixture
def authenticated_client(db, client, user):
    """Create an authenticated test client"""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)

    client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {access_token}'
    return client


# ==================== Auto fixtures ====================

@pytest.fixture(autouse=True)
def reset_sequences():
    """Reset factory sequences before each test"""
    import factory
    factory.Factory.reset_sequence()

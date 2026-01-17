"""Base test class and utilities"""
import pytest
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model

User = get_user_model()


class BaseAPITestCase(APITestCase):
    """Base test case for API tests"""

    @staticmethod
    def get_tokens_for_user(user):
        """Generate JWT tokens for user"""
        refresh = RefreshToken.for_user(user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }

    def authenticate(self, user):
        """Authenticate client with user"""
        tokens = self.get_tokens_for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

    def unauthenticate(self):
        """Remove authentication from client"""
        self.client.credentials()

    def assert_status(self, response, expected_status):
        """Assert response status code"""
        self.assertEqual(
            response.status_code,
            expected_status,
            msg=f"Expected {expected_status}, got {response.status_code}. Response: {response.data}"
        )


@pytest.mark.django_db
class BaseIntegrationTest:
    """Base class for integration tests"""
    pass

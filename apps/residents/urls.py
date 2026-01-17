"""Residents URL configuration"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ResidentViewSet

app_name = 'residents'

router = DefaultRouter()
router.register(r'', ResidentViewSet, basename='resident')

urlpatterns = [
    path('', include(router.urls)),
]

"""Auth URL configuration"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import login_view, logout_view, register_view, me_view

app_name = 'auth'

urlpatterns = [
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_view, name='register'),
    path('me/', me_view, name='me'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

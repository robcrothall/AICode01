"""Auth serializers"""
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
from apps.core.models import TenantUser

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """User detail serializer"""
    tenants = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name',
                  'role', 'phone', 'avatar', 'is_active', 'tenants']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_tenants(self, obj):
        """Get user's tenants with their roles"""
        tenant_users = TenantUser.objects.filter(
            user=obj,
            is_active=True
        ).select_related('tenant')

        return [
            {
                'id': tu.tenant.id,
                'name': tu.tenant.name,
                'code': tu.tenant.code,
                'role': tu.role,
            }
            for tu in tenant_users
        ]


class LoginSerializer(serializers.Serializer):
    """Login serializer - email + password"""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        user = authenticate(username=email, password=password)

        if not user:
            raise serializers.ValidationError("Invalid email or password.")

        if not user.is_active:
            raise serializers.ValidationError("User account is inactive.")

        attrs['user'] = user
        return attrs


class TokenResponseSerializer(serializers.Serializer):
    """Token response serializer"""
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()


class TokenRefreshSerializer(serializers.Serializer):
    """Token refresh serializer"""
    refresh = serializers.CharField()
    access = serializers.CharField(read_only=True)


class RegisterSerializer(serializers.ModelSerializer):
    """Register new user serializer"""
    password = serializers.CharField(write_only=True, min_length=12)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name',
                  'password', 'password_confirm']

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError("Passwords do not match.")
        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            password=validated_data['password'],
        )
        return user

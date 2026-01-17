"""Residents serializers"""
from rest_framework import serializers
from .models import Resident, ResidentContact


class ResidentContactSerializer(serializers.ModelSerializer):
    """Serializer for resident contacts"""

    class Meta:
        model = ResidentContact
        fields = ['id', 'contact_type', 'name',
                  'phone', 'email', 'relationship', 'notes']


class ResidentListSerializer(serializers.ModelSerializer):
    """List view serializer for residents"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    is_current = serializers.BooleanField(
        source='is_current_resident', read_only=True)

    class Meta:
        model = Resident
        fields = ['id', 'full_name', 'apartment_unit',
                  'phone', 'status', 'move_in_date', 'is_current']


class ResidentDetailSerializer(serializers.ModelSerializer):
    """Detail view serializer for residents"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    is_current = serializers.BooleanField(
        source='is_current_resident', read_only=True)
    contacts = ResidentContactSerializer(many=True, read_only=True)

    class Meta:
        model = Resident
        fields = [
            'id', 'full_name', 'first_name', 'last_name', 'email', 'phone',
            'date_of_birth', 'apartment_unit', 'move_in_date', 'move_out_date',
            'status', 'emergency_contact', 'emergency_phone', 'is_current',
            'contacts', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class ResidentCreateUpdateSerializer(serializers.ModelSerializer):
    """Create/Update serializer for residents"""

    class Meta:
        model = Resident
        fields = [
            'first_name', 'last_name', 'email', 'phone', 'date_of_birth',
            'apartment_unit', 'move_in_date', 'move_out_date', 'status',
            'emergency_contact', 'emergency_phone', 'encrypted_ssn'
        ]

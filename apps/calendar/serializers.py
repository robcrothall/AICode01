"""Calendar serializers"""
from rest_framework import serializers
from .models import Event


class EventSerializer(serializers.ModelSerializer):
    """Event serializer"""
    created_by_email = serializers.CharField(
        source='created_by.email', read_only=True)
    resident_name = serializers.CharField(
        source='related_resident.get_full_name', read_only=True)

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'event_date', 'start_time', 'end_time',
            'created_by_email', 'is_birthday', 'resident_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']

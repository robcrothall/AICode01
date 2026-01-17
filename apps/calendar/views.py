"""Calendar views"""
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from datetime import datetime, timedelta

from apps.core.permissions import IsTenantMember
from .models import Event
from .serializers import EventSerializer


class EventViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing calendar events.
    """
    permission_classes = [IsAuthenticated, IsTenantMember]
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['event_date', 'is_birthday']
    ordering_fields = ['event_date', 'start_time']
    ordering = ['event_date', 'start_time']

    def get_queryset(self):
        """Filter events by current tenant"""
        tenant = self.request.current_tenant
        if not tenant:
            return Event.objects.none()
        return Event.objects.filter(tenant=tenant).select_related('created_by', 'related_resident')

    def perform_create(self, serializer):
        """Add tenant and creator to event on create"""
        serializer.save(
            tenant=self.request.current_tenant,
            created_by=self.request.user
        )

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming events for the next 30 days"""
        today = datetime.now().date()
        end_date = today + timedelta(days=30)

        queryset = self.get_queryset().filter(
            event_date__gte=today,
            event_date__lte=end_date
        )

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def birthdays(self, request):
        """Get upcoming birthdays"""
        queryset = self.get_queryset().filter(is_birthday=True)

        today = datetime.now().date()
        end_date = today + timedelta(days=90)

        queryset = queryset.filter(
            event_date__gte=today,
            event_date__lte=end_date
        )

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_month(self, request):
        """Get events for a specific month - ?year=2026&month=1"""
        year = request.query_params.get('year', datetime.now().year)
        month = request.query_params.get('month', datetime.now().month)

        try:
            year = int(year)
            month = int(month)
        except ValueError:
            return Response({'error': 'Invalid year or month'}, status=400)

        from django.utils import timezone
        start_date = timezone.make_aware(datetime(year, month, 1)).date()

        # Calculate end of month
        if month == 12:
            end_date = timezone.make_aware(
                datetime(year + 1, 1, 1)).date() - timedelta(days=1)
        else:
            end_date = timezone.make_aware(
                datetime(year, month + 1, 1)).date() - timedelta(days=1)

        queryset = self.get_queryset().filter(
            event_date__gte=start_date,
            event_date__lte=end_date
        )

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

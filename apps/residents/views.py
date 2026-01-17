"""Residents views"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from apps.core.permissions import IsTenantMember, CanManageTenant
from .models import Resident, ResidentContact
from .serializers import (
    ResidentListSerializer, ResidentDetailSerializer,
    ResidentCreateUpdateSerializer, ResidentContactSerializer
)


class ResidentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing residents.

    List: GET /api/residents/
    Create: POST /api/residents/
    Detail: GET /api/residents/{id}/
    Update: PUT /api/residents/{id}/
    Partial Update: PATCH /api/residents/{id}/
    Delete: DELETE /api/residents/{id}/ (archives instead of deleting)
    """
    permission_classes = [IsAuthenticated, IsTenantMember]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'move_in_date', 'move_out_date']
    search_fields = ['first_name', 'last_name',
                     'email', 'phone', 'apartment_unit']
    ordering_fields = ['first_name', 'last_name',
                       'apartment_unit', 'move_in_date']
    ordering = ['last_name', 'first_name']

    def get_queryset(self):
        """Filter residents by current tenant"""
        tenant = self.request.current_tenant
        if not tenant:
            return Resident.objects.none()
        return Resident.objects.filter(tenant=tenant)

    def get_serializer_class(self):
        """Choose serializer based on action"""
        if self.action == 'list':
            return ResidentListSerializer
        elif self.action == 'retrieve':
            return ResidentDetailSerializer
        else:
            return ResidentCreateUpdateSerializer

    def perform_create(self, serializer):
        """Add tenant to resident on create"""
        serializer.save(tenant=self.request.current_tenant)

    def perform_destroy(self, instance):
        """Archive resident instead of deleting"""
        instance.status = 'archived'
        instance.save()

    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get currently active residents"""
        queryset = self.get_queryset().filter(status='active')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, CanManageTenant])
    def add_contact(self, request, pk=None):
        """Add contact to a resident"""
        resident = self.get_object()
        serializer = ResidentContactSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(resident=resident)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def contacts(self, request, pk=None):
        """Get all contacts for a resident"""
        resident = self.get_object()
        contacts = resident.contacts.all()
        serializer = ResidentContactSerializer(contacts, many=True)
        return Response(serializer.data)

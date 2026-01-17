"""Tasks views"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils import timezone

from apps.core.permissions import IsTenantMember, IsStaffOrAdmin
from .models import Task, TaskComment
from .serializers import (
    TaskListSerializer, TaskDetailSerializer,
    TaskCreateUpdateSerializer, TaskCommentSerializer
)


class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing tasks.

    List: GET /api/tasks/
    Create: POST /api/tasks/
    Detail: GET /api/tasks/{id}/
    Update: PUT /api/tasks/{id}/
    Partial Update: PATCH /api/tasks/{id}/
    Delete: DELETE /api/tasks/{id}/
    """
    permission_classes = [IsAuthenticated, IsTenantMember]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority', 'assigned_to', 'due_date']
    search_fields = ['title', 'description']
    ordering_fields = ['priority', 'due_date', 'created_at']
    ordering = ['-priority', 'due_date']

    def get_queryset(self):
        """Filter tasks by current tenant"""
        tenant = self.request.current_tenant
        if not tenant:
            return Task.objects.none()

        queryset = Task.objects.filter(tenant=tenant).select_related(
            'assigned_to', 'created_by'
        )

        # If user is resident, only show their own tasks
        from apps.core.models import TenantUser
        tenant_user = TenantUser.objects.filter(
            user=self.request.user,
            tenant=tenant
        ).first()

        if tenant_user and tenant_user.role == 'resident':
            queryset = queryset.filter(assigned_to=self.request.user)

        return queryset

    def get_serializer_class(self):
        """Choose serializer based on action"""
        if self.action == 'list':
            return TaskListSerializer
        elif self.action == 'retrieve':
            return TaskDetailSerializer
        else:
            return TaskCreateUpdateSerializer

    def perform_create(self, serializer):
        """Add tenant and creator to task on create"""
        serializer.save(
            tenant=self.request.current_tenant,
            created_by=self.request.user
        )

    def get_permissions(self):
        """
        Allow residents to view/update only their assigned tasks,
        admins/staff can manage all tasks.
        """
        if self.action in ['create', 'destroy', 'perform_update']:
            self.permission_classes = [IsAuthenticated, IsStaffOrAdmin]
        return super().get_permissions()

    @action(detail=False, methods=['get'])
    def assigned_to_me(self, request):
        """Get tasks assigned to current user"""
        queryset = self.get_queryset().filter(assigned_to=request.user)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get pending tasks"""
        queryset = self.get_queryset().filter(status='pending')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def mark_complete(self, request, pk=None):
        """Mark a task as completed"""
        task = self.get_object()

        if not (request.user == task.assigned_to or
                self.request.current_tenant.user_assignments.filter(
                    user=request.user,
                    role__in=['staff', 'complex_admin', 'super_admin']
                ).exists()):
            return Response(
                {'detail': 'You cannot complete this task'},
                status=status.HTTP_403_FORBIDDEN
            )

        task.status = 'completed'
        task.completed_at = timezone.now()
        task.save()

        serializer = self.get_serializer(task)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def add_comment(self, request, pk=None):
        """Add a comment to a task"""
        task = self.get_object()
        serializer = TaskCommentSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(task=task, author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def comments(self, request, pk=None):
        """Get all comments for a task"""
        task = self.get_object()
        comments = task.comments.all()
        serializer = TaskCommentSerializer(comments, many=True)
        return Response(serializer.data)

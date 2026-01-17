"""Tasks serializers"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Task, TaskComment

User = get_user_model()


class UserSimpleSerializer(serializers.ModelSerializer):
    """Simple user serializer for nested use"""

    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name']


class TaskCommentSerializer(serializers.ModelSerializer):
    """Serializer for task comments"""
    author = UserSimpleSerializer(read_only=True)

    class Meta:
        model = TaskComment
        fields = ['id', 'author', 'text', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class TaskListSerializer(serializers.ModelSerializer):
    """List view serializer for tasks"""
    assigned_to = UserSimpleSerializer(read_only=True)
    created_by = UserSimpleSerializer(read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'status', 'priority', 'assigned_to', 'created_by',
            'due_date', 'created_at'
        ]


class TaskDetailSerializer(serializers.ModelSerializer):
    """Detail view serializer for tasks"""
    assigned_to = UserSimpleSerializer(read_only=True)
    created_by = UserSimpleSerializer(read_only=True)
    comments = TaskCommentSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority', 'assigned_to',
            'created_by', 'due_date', 'completed_at', 'comments',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_by',
                            'created_at', 'updated_at', 'completed_at']


class TaskCreateUpdateSerializer(serializers.ModelSerializer):
    """Create/Update serializer for tasks"""
    assigned_to_id = serializers.IntegerField(
        write_only=True, required=False, allow_null=True)

    class Meta:
        model = Task
        fields = [
            'title', 'description', 'status', 'priority',
            'assigned_to_id', 'due_date'
        ]

    def validate_assigned_to_id(self, value):
        """Validate assigned_to user exists"""
        if value is not None:
            try:
                User.objects.get(id=value)
            except User.DoesNotExist:
                raise serializers.ValidationError("User not found")
        return value

    def create(self, validated_data):
        assigned_to_id = validated_data.pop('assigned_to_id', None)
        task = Task.objects.create(**validated_data)

        if assigned_to_id:
            task.assigned_to_id = assigned_to_id
            task.save()

        return task

    def update(self, instance, validated_data):
        assigned_to_id = validated_data.pop('assigned_to_id', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if assigned_to_id is not None:
            instance.assigned_to_id = assigned_to_id

        instance.save()
        return instance

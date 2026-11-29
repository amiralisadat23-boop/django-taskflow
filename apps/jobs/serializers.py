from rest_framework import serializers
from .models import Job

class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = [
            "id", "task_type", "payload", "status", "attempts", "max_retries",
            "result", "error", "created_at", "updated_at", "started_at", "finished_at",
        ]
        read_only_fields = [
            "id", "status", "attempts", "result", "error",
            "created_at", "updated_at", "started_at", "finished_at",
        ]

    def validate_task_type(self, value):
        allowed = {"demo.echo", "demo.fail_once"}
        if value not in allowed:
            raise serializers.ValidationError(f"Unsupported task_type. Choose one of: {', '.join(sorted(allowed))}.")
        return value

    def validate_max_retries(self, value):
        if value > 10:
            raise serializers.ValidationError("max_retries cannot exceed 10.")
        return value

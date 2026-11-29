from django.contrib import admin
from .models import Job

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("id", "task_type", "status", "attempts", "created_at")
    list_filter = ("status", "task_type")
    search_fields = ("id", "task_type", "error")
    readonly_fields = ("created_at", "updated_at", "started_at", "finished_at")

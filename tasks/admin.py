from django.contrib import admin
from .models import Task, Submission


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'assigned_to', 'status', 'created_at', 'deadline')
    list_filter = ('status', 'created_by__role', 'assigned_to__role')
    search_fields = ('title', 'description')


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('task', 'employee', 'submitted_at')
    list_filter = ('employee',)

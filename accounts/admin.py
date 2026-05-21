from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    Extend default UserAdmin to show role, boss, manager fields.
    """
    list_display = ('username', 'email', 'role', 'boss', 'manager', 'is_staff')
    list_filter = ('role',)
    fieldsets = UserAdmin.fieldsets + (
        ('Роль и иерархия', {
            'fields': ('role', 'boss', 'manager')
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Роль и иерархия', {
            'fields': ('role', 'boss', 'manager')
        }),
    )

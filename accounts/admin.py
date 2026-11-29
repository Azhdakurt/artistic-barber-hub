from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Manage custom users in the Django admin panel."""

    model = User

    list_display = (
        'email',
        'first_name',
        'last_name',
        'role',
        'is_email_verified',
        'is_staff',
    )

    list_filter = (
        'role',
        'is_email_verified',
        'is_staff',
        'is_active',
    )

    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'phone_number'),
        }),
        ('Account Details', {
            'fields': ('role', 'is_email_verified'),
        }),
        ('Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions',
            ),
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined'),
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'password1',
                'password2',
                'role',
                'is_staff',
                'is_active',
            ),
        }),
    )

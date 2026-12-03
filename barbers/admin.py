
from django.contrib import admin


from .models import (
    Service,
    BarberProfile,
    BarberService,
    WorkingHours,
    TimeOff,
    BarberBreak,
)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    """Manage barber shop services in Django Admin."""

    list_display = (
        'name',
        'duration_minutes',
        'price',
        'is_active',
        'created_at',
    )

    list_filter = ('is_active',)

    search_fields = ('name', 'description')

    list_editable = ('is_active',)

    ordering = ('name',)


@admin.register(BarberProfile)
class BarberProfileAdmin(admin.ModelAdmin):
    """Manage barber profiles in Django Admin."""

    list_display = (
        'user',
        'years_of_experience',
        'is_active',
    )

    list_filter = ('is_active',)

    search_fields = (
        'user__email',
        'user__first_name',
        'user__last_name',
    )

    list_editable = ('is_active',)


@admin.register(BarberService)
class BarberServiceAdmin(admin.ModelAdmin):
    """Manage services assigned to each barber."""

    list_display = (
        'barber',
        'service',
        'is_active',
    )

    list_filter = (
        'is_active',
        'service',
    )

    search_fields = (
        'barber__user__email',
        'service__name',
    )

    list_editable = ('is_active',)


@admin.register(WorkingHours)
class WorkingHoursAdmin(admin.ModelAdmin):
    """Manage weekly working hours for barbers."""

    list_display = (
        'barber',
        'day_of_week',
        'start_time',
        'end_time',
    )

    list_filter = ('day_of_week',)

    search_fields = (
        'barber__user__email',
        'barber__user__first_name',
        'barber__user__last_name',
    )

    ordering = ('barber', 'day_of_week', 'start_time')


@admin.register(TimeOff)
class TimeOffAdmin(admin.ModelAdmin):
    """Manage barber holidays and unavailable periods."""

    list_display = (
        'barber',
        'start_datetime',
        'end_datetime',
        'reason',
    )

    list_filter = (
        'start_datetime',
    )

    search_fields = (
        'barber__user__email',
        'barber__user__first_name',
        'barber__user__last_name',
        'reason',
    )

    ordering = ('start_datetime',)


@admin.register(BarberBreak)
class BarberBreakAdmin(admin.ModelAdmin):
    """Manage recurring weekly breaks for barbers."""

    list_display = (
        'barber',
        'day_of_week',
        'start_time',
        'end_time',
    )

    list_filter = ('day_of_week',)

    search_fields = (
        'barber__user__email',
        'barber__user__first_name',
        'barber__user__last_name',
    )

    ordering = ('barber', 'day_of_week', 'start_time')

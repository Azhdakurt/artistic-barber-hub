
from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'customer',
        'barber',
        'service',
        'start_datetime',
        'status',
    )

    list_filter = (
        'status',
        'barber',
        'service',
    )

    search_fields = (
        'customer__email',
        'barber__user__email',
        'service__name',
    )

    ordering = ('-start_datetime',)

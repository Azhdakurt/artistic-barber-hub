
from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class Booking(models.Model):
    """Represent a customer's barber appointment."""

    STATUS_CHOICES = [
        ('pending_payment', 'Pending Payment'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('no_show', 'No Show'),
        ('cancelled', 'Cancelled'),
    ]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    barber = models.ForeignKey(
        'barbers.BarberProfile',
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    service = models.ForeignKey(
        'barbers.Service',
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    start_datetime = models.DateTimeField()

    end_datetime = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending_payment'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_datetime']

    def clean(self):
        super().clean()

        if (
            self.start_datetime
            and self.end_datetime
            and self.end_datetime <= self.start_datetime
        ):
            raise ValidationError({
                'end_datetime': (
                    'The booking end time must be after '
                    'the start time.'
                )
            })

    def __str__(self):
        return (
            f"{self.customer.email} - "
            f"{self.service.name} - "
            f"{self.start_datetime:%d %b %Y %H:%M}"
        )

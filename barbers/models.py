
from django.db import models
from django.core.exceptions import ValidationError
from decimal import Decimal


class Service(models.Model):
    """Represent a service offered by the barber shop."""

    name = models.CharField(max_length=100, unique=True)

    description = models.TextField(blank=True)

    duration_minutes = models.PositiveIntegerField(
        default=30
    )

    price = models.DecimalField(
        max_digits=6,
        decimal_places=2
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def clean(self):
        super().clean()

        if (
            self.duration_minutes is not None
            and (
                self.duration_minutes <= 0
                or self.duration_minutes % 15 != 0
            )
        ):
            raise ValidationError({
                'duration_minutes': (
                    'Service duration must be a positive '
                    'multiple of 15 minutes.'
                )
            })

        if (
            self.price is not None
            and self.price < Decimal('0.00')
        ):
            raise ValidationError({
                'price': 'Service price cannot be negative.'
            })

    def __str__(self):
        return self.name


class BarberProfile(models.Model):
    """Store professional information for each barber."""

    user = models.OneToOneField(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='barber_profile'
    )

    bio = models.TextField(blank=True)

    years_of_experience = models.PositiveIntegerField(
        default=0
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.email


class BarberService(models.Model):
    """Link barbers to the services they provide."""

    barber = models.ForeignKey(
        BarberProfile,
        on_delete=models.CASCADE,
        related_name='barber_services'
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='barber_services'
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['barber', 'service'],
                name='unique_barber_service'
            )
        ]

    def __str__(self):
        return f"{self.barber} - {self.service}"


class WorkingHours(models.Model):
    """Store each barber's weekly working schedule."""

    WEEKDAYS = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]

    barber = models.ForeignKey(
        BarberProfile,
        on_delete=models.CASCADE,
        related_name='working_hours'
    )

    day_of_week = models.IntegerField(
        choices=WEEKDAYS
    )

    start_time = models.TimeField()

    end_time = models.TimeField()

    class Meta:
        ordering = ['day_of_week', 'start_time']
        verbose_name = 'Working Hour'
        verbose_name_plural = 'Working Hours'

    def clean(self):
        super().clean()

        if (
            self.start_time
            and self.end_time
            and self.end_time <= self.start_time
        ):
            raise ValidationError({
                'end_time': (
                    'Working hours must end after they start.'
                )
            })

    def __str__(self):
        return (
            f"{self.barber} - "
            f"{self.get_day_of_week_display()} "
            f"({self.start_time} - {self.end_time})"
        )


class TimeOff(models.Model):
    """Store barber holidays and unavailable periods."""

    barber = models.ForeignKey(
        BarberProfile,
        on_delete=models.CASCADE,
        related_name='time_off'
    )

    start_datetime = models.DateTimeField()

    end_datetime = models.DateTimeField()

    reason = models.CharField(
        max_length=200,
        blank=True
    )

    def clean(self):
        super().clean()

        if (
            self.start_datetime
            and self.end_datetime
            and self.end_datetime <= self.start_datetime
        ):
            raise ValidationError({
                'end_datetime': (
                    'Time off must end after it starts.'
                )
            })

    def __str__(self):
        return (
            f"{self.barber} - "
            f"{self.start_datetime:%d %b %Y %H:%M} "
            f"to {self.end_datetime:%d %b %Y %H:%M}"
        )


class BarberBreak(models.Model):
    """Store recurring weekly breaks for each barber."""

    barber = models.ForeignKey(
        BarberProfile,
        on_delete=models.CASCADE,
        related_name='breaks'
    )

    day_of_week = models.IntegerField(
        choices=WorkingHours.WEEKDAYS
    )

    start_time = models.TimeField()

    end_time = models.TimeField()

    class Meta:
        ordering = ['day_of_week', 'start_time']
        verbose_name = 'Barber Break'
        verbose_name_plural = 'Barber Breaks'

    def clean(self):
        super().clean()

        if (
            self.start_time
            and self.end_time
            and self.end_time <= self.start_time
        ):
            raise ValidationError({
                'end_time': (
                    'Break end time must be after '
                    'the start time.'
                )
            })

    def __str__(self):
        return (
            f"{self.barber} - "
            f"{self.get_day_of_week_display()} "
            f"({self.start_time} - {self.end_time})"
        )

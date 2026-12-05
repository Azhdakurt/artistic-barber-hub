
from datetime import time

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from .models import WorkingHours, BarberBreak, TimeOff, Service
from datetime import timedelta
from django.utils import timezone
from decimal import Decimal


class WorkingHoursValidationTests(SimpleTestCase):

    def test_end_time_must_be_after_start_time(self):
        working_hours = WorkingHours(
            day_of_week=0,
            start_time=time(18, 0),
            end_time=time(9, 0),
        )

        with self.assertRaises(ValidationError):
            working_hours.clean()

    def test_end_time_cannot_equal_start_time(self):
        working_hours = WorkingHours(
            day_of_week=0,
            start_time=time(9, 0),
            end_time=time(9, 0),
        )

        with self.assertRaises(ValidationError):
            working_hours.clean()

    def test_valid_working_hours(self):
        working_hours = WorkingHours(
            day_of_week=0,
            start_time=time(9, 0),
            end_time=time(18, 0),
        )

        try:
            working_hours.clean()
        except ValidationError:
            self.fail(
                "Valid working hours should not "
                "raise a ValidationError."
            )


class BarberBreakValidationTests(SimpleTestCase):

    def test_break_end_time_must_be_after_start_time(self):
        barber_break = BarberBreak(
            day_of_week=0,
            start_time=time(14, 0),
            end_time=time(13, 0),
        )

        with self.assertRaises(ValidationError):
            barber_break.clean()

    def test_break_end_time_cannot_equal_start_time(self):
        barber_break = BarberBreak(
            day_of_week=0,
            start_time=time(13, 0),
            end_time=time(13, 0),
        )

        with self.assertRaises(ValidationError):
            barber_break.clean()

    def test_valid_break_times(self):
        barber_break = BarberBreak(
            day_of_week=0,
            start_time=time(13, 0),
            end_time=time(14, 0),
        )

        try:
            barber_break.clean()
        except ValidationError:
            self.fail(
                "Valid break times should not "
                "raise a ValidationError."
            )


class TimeOffValidationTests(SimpleTestCase):

    def test_end_datetime_must_be_after_start_datetime(self):
        start = timezone.now()

        time_off = TimeOff(
            start_datetime=start,
            end_datetime=start - timedelta(hours=4),
        )

        with self.assertRaises(ValidationError):
            time_off.clean()

    def test_end_datetime_cannot_equal_start_datetime(self):
        start = timezone.now()

        time_off = TimeOff(
            start_datetime=start,
            end_datetime=start,
        )

        with self.assertRaises(ValidationError):
            time_off.clean()

    def test_valid_time_off(self):
        start = timezone.now()

        time_off = TimeOff(
            start_datetime=start,
            end_datetime=start + timedelta(hours=4),
        )

        try:
            time_off.clean()
        except ValidationError:
            self.fail(
                "Valid time off dates should not "
                "raise a ValidationError."
            )


class ServiceValidationTests(SimpleTestCase):

    def test_duration_must_be_multiple_of_15(self):
        service = Service(
            name='Test Haircut',
            duration_minutes=20,
            price=Decimal('25.00'),
        )

        with self.assertRaises(ValidationError):
            service.clean()

    def test_valid_service_durations(self):
        for duration in [15, 30, 45, 60]:
            with self.subTest(duration=duration):
                service = Service(
                    name='Test Haircut',
                    duration_minutes=duration,
                    price=Decimal('25.00'),
                )

                try:
                    service.clean()
                except ValidationError:
                    self.fail(
                        f"{duration} minutes should be valid."
                    )

    def test_service_duration_cannot_be_zero(self):
        service = Service(
            name='Test Haircut',
            duration_minutes=0,
            price=Decimal('25.00'),
        )

        with self.assertRaises(ValidationError):
            service.clean()

    def test_service_price_cannot_be_negative(self):
        service = Service(
            name='Test Haircut',
            duration_minutes=30,
            price=Decimal('-10.00'),
        )

        with self.assertRaises(ValidationError):
            service.clean()

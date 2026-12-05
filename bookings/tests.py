
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from django.utils import timezone

from .models import Booking


class BookingValidationTests(SimpleTestCase):

    def test_end_time_must_be_after_start_time(self):
        start = timezone.now()

        booking = Booking(
            start_datetime=start,
            end_datetime=start - timedelta(minutes=30),
        )

        with self.assertRaises(ValidationError):
            booking.clean()

    def test_end_time_cannot_equal_start_time(self):
        start = timezone.now()

        booking = Booking(
            start_datetime=start,
            end_datetime=start,
        )

        with self.assertRaises(ValidationError):
            booking.clean()

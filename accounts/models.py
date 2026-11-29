from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import CustomUserManager


class User(AbstractUser):
    """Custom user model for Artistic Barber Hub."""

    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('barber', 'Barber'),
        ('admin', 'Admin'),
    ]

    username = None
    email = models.EmailField(unique=True)

    phone_number = models.CharField(
        max_length=20,
        blank=True,
    )
    is_email_verified = models.BooleanField(default=False)

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='customer',
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

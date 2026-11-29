from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class CustomerRegistrationForm(UserCreationForm):
    """Registration form for new Artistic Barber Hub customers."""

    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    phone_number = forms.CharField(max_length=20, required=True)

    class Meta:
        model = User
        fields = (
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'password1',
            'password2',
        )

    def save(self, commit=True):
        """Save new registrations with the customer role."""
        user = super().save(commit=False)
        user.role = 'customer'
        user.is_email_verified = False

        if commit:
            user.save()

        return user

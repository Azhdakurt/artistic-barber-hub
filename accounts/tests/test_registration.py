
from django.test import TestCase
from django.urls import reverse

from accounts.models import User

from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from accounts.tokens import email_verification_token

from datetime import datetime, timedelta
from unittest.mock import patch


class CustomerRegistrationTests(TestCase):
    """Test customer registration functionality."""

    def test_customer_can_register_successfully(self):
        """A valid registration creates an unverified customer."""

        registration_data = {
            'first_name': 'Emma',
            'last_name': 'Smith',
            'email': 'emma.registration@example.com',
            'phone_number': '07123456789',
            'password1': 'SecureTestPassword123!',
            'password2': 'SecureTestPassword123!',
        }

        response = self.client.post(
            reverse('accounts:register'),
            data=registration_data,
        )

        self.assertEqual(response.status_code, 302)

        user = User.objects.get(
            email='emma.registration@example.com'
        )

        self.assertEqual(user.first_name, 'Emma')
        self.assertEqual(user.last_name, 'Smith')
        self.assertEqual(user.role, 'customer')
        self.assertFalse(user.is_email_verified)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_duplicate_email_registration_is_rejected(self):
        """Customers cannot register with an existing email."""

        User.objects.create_user(
            email='emma@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            last_name='Smith',
        )

        registration_data = {
            'first_name': 'Oliver',
            'last_name': 'Brown',
            'email': 'emma@example.com',
            'phone_number': '07123456789',
            'password1': 'AnotherSecurePassword123!',
            'password2': 'AnotherSecurePassword123!',
        }

        response = self.client.post(
            reverse('accounts:register'),
            data=registration_data,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            User.objects.filter(email='emma@example.com').count(),
            1,
        )
        self.assertContains(
            response,
            'An account with this email address already exists.',
        )

    def test_unverified_customer_cannot_log_in(self):
        """Customers must verify their email before logging in."""

        User.objects.create_user(
            email='unverified@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            last_name='Smith',
            role='customer',
            is_email_verified=False,
        )

        response = self.client.post(
            reverse('accounts:login'),
            data={
                'username': 'unverified@example.com',
                'password': 'SecureTestPassword123!',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse('_auth_user_id' in self.client.session)
        self.assertContains(
            response,
            'Please verify your email address before logging in.',
        )

    def test_verified_customer_can_log_in(self):
        """Verified customers can log in successfully."""

        user = User.objects.create_user(
            email='verified@example.com',
            password='SecureTestPassword123!',
            first_name='Oliver',
            last_name='Brown',
            role='customer',
            is_email_verified=True,
        )

        response = self.client.post(
            reverse('accounts:login'),
            data={
                'username': 'verified@example.com',
                'password': 'SecureTestPassword123!',
            },
        )

        self.assertRedirects(
            response,
            reverse('accounts:dashboard'),
        )

        self.assertEqual(
            int(self.client.session['_auth_user_id']),
            user.pk,
        )

    def test_valid_email_verification_link(self):
        """A valid verification link verifies the customer email."""

        user = User.objects.create_user(
            email='verification@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            last_name='Smith',
            role='customer',
            is_email_verified=False,
        )

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = email_verification_token.make_token(user)

        verification_url = reverse(
            'accounts:verify_email',
            kwargs={
                'uidb64': uid,
                'token': token,
            },
        )

        response = self.client.get(verification_url)

        user.refresh_from_db()

        self.assertTrue(user.is_email_verified)

        self.assertRedirects(
            response,
            reverse('accounts:login'),
        )

    def test_invalid_email_verification_link(self):
        """An invalid verification token must not verify the user."""

        user = User.objects.create_user(
            email='invalid@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            last_name='Smith',
            role='customer',
            is_email_verified=False,
        )

        uid = urlsafe_base64_encode(force_bytes(user.pk))

        verification_url = reverse(
            'accounts:verify_email',
            kwargs={
                'uidb64': uid,
                'token': 'invalid-token',
            },
        )

        response = self.client.get(verification_url)

        user.refresh_from_db()

        self.assertFalse(user.is_email_verified)

        self.assertRedirects(
            response,
            reverse('accounts:login'),
        )

    def test_verification_link_cannot_be_reused(self):
        """A verification token becomes invalid after successful use."""

        user = User.objects.create_user(
            email='reuse@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            last_name='Smith',
            role='customer',
            is_email_verified=False,
        )

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = email_verification_token.make_token(user)

        verification_url = reverse(
            'accounts:verify_email',
            kwargs={
                'uidb64': uid,
                'token': token,
            },
        )

        first_response = self.client.get(verification_url)

        user.refresh_from_db()

        self.assertTrue(user.is_email_verified)
        self.assertRedirects(
            first_response,
            reverse('accounts:login'),
        )

        self.assertFalse(
            email_verification_token.check_token(user, token)
        )

        second_response = self.client.get(verification_url)

        self.assertRedirects(
            second_response,
            reverse('accounts:login'),
        )

        self.assertFalse(
            email_verification_token.check_token(user, token)
        )

    def test_expired_email_verification_token(self):
        """Email verification tokens expire after 24 hours."""

        user = User.objects.create_user(
            email='expired@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            last_name='Smith',
            role='customer',
            is_email_verified=False,
        )

        original_time = datetime.now()

        with patch(
            'django.contrib.auth.tokens.PasswordResetTokenGenerator._now',
            return_value=original_time,
        ):
            token = email_verification_token.make_token(user)

        expired_time = original_time + timedelta(
            hours=24,
            seconds=1,
        )

        with patch(
            'django.contrib.auth.tokens.PasswordResetTokenGenerator._now',
            return_value=expired_time,
        ):
            is_valid = email_verification_token.check_token(
                user,
                token,
            )

        self.assertFalse(is_valid)

    def test_verification_token_cannot_verify_another_user(self):
        """A verification token must only work for its owner."""

        emma = User.objects.create_user(
            email='emma.security@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            role='customer',
            is_email_verified=False,
        )

        oliver = User.objects.create_user(
            email='oliver.security@example.com',
            password='SecureTestPassword123!',
            first_name='Oliver',
            role='customer',
            is_email_verified=False,
        )

        emma_token = email_verification_token.make_token(emma)

        oliver_uid = urlsafe_base64_encode(
            force_bytes(oliver.pk)
        )

        verification_url = reverse(
            'accounts:verify_email',
            kwargs={
                'uidb64': oliver_uid,
                'token': emma_token,
            },
        )

        response = self.client.get(verification_url)

        emma.refresh_from_db()
        oliver.refresh_from_db()

        self.assertFalse(emma.is_email_verified)
        self.assertFalse(oliver.is_email_verified)

        self.assertRedirects(
            response,
            reverse('accounts:login'),
        )

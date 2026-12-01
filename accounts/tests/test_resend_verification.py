
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'
)
class ResendVerificationEmailTests(TestCase):
    """Tests for resending email verification links."""

    def test_unverified_customer_receives_verification_email(self):
        """An unverified customer can request a new verification email."""

        user = User.objects.create_user(
            email='resend@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            last_name='Smith',
            role='customer',
            is_email_verified=False,
        )

        response = self.client.post(
            reverse('accounts:resend_verification'),
            data={'email': user.email},
        )

        self.assertRedirects(
            response,
            reverse('accounts:resend_verification'),
        )

        self.assertEqual(len(mail.outbox), 1)

        self.assertIn(
            user.email,
            mail.outbox[0].to,
        )

        self.assertIn(
            'Verify Your Email',
            mail.outbox[0].subject,
        )

    def test_verified_customer_does_not_receive_verification_email(self):
        """Verified customers should not receive another verification email."""

        user = User.objects.create_user(
            email='verified.resend@example.com',
            password='SecureTestPassword123!',
            first_name='Oliver',
            last_name='Brown',
            role='customer',
            is_email_verified=True,
        )

        response = self.client.post(
            reverse('accounts:resend_verification'),
            data={'email': user.email},
        )

        self.assertRedirects(
            response,
            reverse('accounts:resend_verification'),
        )

        self.assertEqual(len(mail.outbox), 0)

    def test_unregistered_email_does_not_receive_verification(self):
        """Unknown email addresses should not receive verification emails."""

        response = self.client.post(
            reverse('accounts:resend_verification'),
            data={
                'email': 'unknown@example.com',
            },
            follow=True,
        )

        self.assertEqual(len(mail.outbox), 0)

        self.assertContains(
            response,
            'If an unverified account exists with this '
            'email address, a verification link will be sent.',
        )

        self.assertEqual(response.status_code, 200)

    def test_resend_verification_email_rate_limit(self):
        """Only one verification email is sent within five minutes."""

        user = User.objects.create_user(
            email='ratelimit@example.com',
            password='SecureTestPassword123!',
            first_name='Emma',
            last_name='Smith',
            role='customer',
            is_email_verified=False,
        )

        resend_url = reverse('accounts:resend_verification')

        first_response = self.client.post(
            resend_url,
            data={'email': user.email},
        )

        second_response = self.client.post(
            resend_url,
            data={'email': user.email},
        )

        self.assertRedirects(first_response, resend_url)
        self.assertRedirects(second_response, resend_url)

        self.assertEqual(len(mail.outbox), 1)

    def test_resend_verification_ip_rate_limit(self):
        """Only five resend requests per IP are processed in five minutes."""

        resend_url = reverse('accounts:resend_verification')

        for number in range(6):
            User.objects.create_user(
                email=f'customer{number}@example.com',
                password='SecureTestPassword123!',
                first_name='Test',
                role='customer',
                is_email_verified=False,
            )

        for number in range(6):
            response = self.client.post(
                resend_url,
                data={
                    'email': f'customer{number}@example.com',
                },
                REMOTE_ADDR='192.0.2.10',
            )

            self.assertRedirects(response, resend_url)

        self.assertEqual(len(mail.outbox), 5)

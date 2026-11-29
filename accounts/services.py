from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from .tokens import email_verification_token


def send_verification_email(request, user):
    """Send an email verification link to a customer."""

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = email_verification_token.make_token(user)

    verification_path = reverse(
        'accounts:verify_email',
        kwargs={
            'uidb64': uid,
            'token': token,
        },
    )

    verification_url = request.build_absolute_uri(
        verification_path
    )

    context = {
        'user': user,
        'verification_url': verification_url,
    }

    html_message = render_to_string(
        'accounts/emails/verification_email.html',
        context,
    )

    email = EmailMultiAlternatives(
        subject='Verify Your Email | Artistic Barber Hub',
        body=(
            f'Hi {user.first_name},\n\n'
            'Please verify your email address:\n'
            f'{verification_url}\n\n'
            'If you did not create this account, '
            'you can ignore this email.\n\n'
            'Artistic Barber Hub Team'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )

    email.attach_alternative(html_message, 'text/html')
    email.send()

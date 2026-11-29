
import hashlib

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.shortcuts import redirect, render
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.views.decorators.http import require_http_methods

from .forms import (
    CustomerRegistrationForm,
    ResendVerificationEmailForm,
)
from .models import User
from .services import send_verification_email
from .tokens import email_verification_token


def customer_register(request):
    """Handle customer registration."""

    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            send_verification_email(request, user)

            messages.success(
                request,
                'Your account has been created successfully. '
                'Please check your email to verify your account.'
            )

            return redirect('accounts:login')
    else:
        form = CustomerRegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form},
    )


@login_required(login_url='accounts:login')
def customer_dashboard(request):
    """Display the customer dashboard after login."""

    return render(
        request,
        'accounts/dashboard.html',
    )


def verify_email(request, uidb64, token):
    """Verify a customer's email address using a secure token."""

    try:
        user_id = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=user_id)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and email_verification_token.check_token(
        user, token
    ):
        user.is_email_verified = True
        user.save(update_fields=['is_email_verified'])

        messages.success(
            request,
            'Your email address has been verified successfully. '
            'You can now log in.'
        )

        return redirect('accounts:login')

    messages.error(
        request,
        'This verification link is invalid or has expired.'
    )

    return redirect('accounts:login')


@require_http_methods(['GET', 'POST'])
def resend_verification_email(request):
    """Allow customers to request a new verification email."""

    if request.method == 'POST':
        form = ResendVerificationEmailForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data['email'].strip().lower()

            email_hash = hashlib.sha256(
                email.encode('utf-8')
            ).hexdigest()
            cache_key = f'verification_resend:{email_hash}'

            client_ip = request.META.get(
                'REMOTE_ADDR', 'unknown'
            )

            ip_hash = hashlib.sha256(
                client_ip.encode('utf-8')
            ).hexdigest()
            ip_cache_key = f'verification_ip:{ip_hash}'

            if cache.add(ip_cache_key, 1, timeout=300):
                ip_request_count = 1
            else:
                try:
                    ip_request_count = cache.incr(ip_cache_key)
                except ValueError:
                    ip_request_count = 6

            if ip_request_count <= 5:
                if cache.add(cache_key, True, timeout=300):
                    user = User.objects.filter(
                        email__iexact=email,
                        role='customer',
                        is_email_verified=False,
                    ).first()

                    if user is not None:
                        send_verification_email(request, user)

            messages.success(
                request,
                'If an unverified account exists with this '
                'email address, a verification link will be sent.'
            )

            return redirect('accounts:resend_verification')
    else:
        form = ResendVerificationEmailForm()

    return render(
        request,
        'accounts/resend_verification.html',
        {'form': form},
    )

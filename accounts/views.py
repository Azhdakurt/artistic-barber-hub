
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

from .forms import CustomerRegistrationForm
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

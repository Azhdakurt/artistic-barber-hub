from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import CustomerRegistrationForm


def customer_register(request):
    """Handle customer registration."""

    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your account has been created successfully. '
                'You can now log in.'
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


from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class VerifiedEmailAuthenticationForm(AuthenticationForm):
    """Require customers to verify their email before logging in."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)

        if (
            user.role == 'customer'
            and not user.is_email_verified
        ):
            raise ValidationError(
                _(
                    'Please verify your email address before '
                    'logging in. Check your email for the '
                    'verification link.'
                ),
                code='email_not_verified',
            )


class CustomerLoginView(LoginView):
    """Login view with email verification enforcement."""

    template_name = 'accounts/login.html'
    authentication_form = VerifiedEmailAuthenticationForm
    redirect_authenticated_user = True

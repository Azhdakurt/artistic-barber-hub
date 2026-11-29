
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .auth_views import CustomerLoginView

app_name = 'accounts'

urlpatterns = [
    path(
        'register/',
        views.customer_register,
        name='register',
    ),
    path(
        'login/',
        CustomerLoginView.as_view(),
        name='login',
    ),
    path(
        'logout/',
        auth_views.LogoutView.as_view(
            next_page='accounts:login'
        ),
        name='logout',
    ),
    path(
        'dashboard/',
        views.customer_dashboard,
        name='dashboard',
    ),
    path(
        'verify-email/<uidb64>/<token>/',
        views.verify_email,
        name='verify_email',
    ),

    path(
        'resend-verification/',
        views.resend_verification_email,
        name='resend_verification',
    ),

]

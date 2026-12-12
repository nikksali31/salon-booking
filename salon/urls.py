from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("about/", views.about, name="about"),
    path("staff-options/", views.staff_options, name="staff_options"),
    path("book/", views.booking, name="booking"),
    path("book/success/<int:appointment_id>/", views.booking_success, name="booking_success"),
    path("payments/verify/<int:appointment_id>/", views.verify_payment, name="payment_verify"),
    path("payments/cancel/<int:appointment_id>/", views.cancel_payment, name="payment_cancel"),
    path("payments/retry/<int:appointment_id>/", views.retry_payment, name="payment_retry"),
    path("account/bookings/<int:appointment_id>/cancel/", views.cancel_booking, name="cancel_booking"),
    path("account/register/", views.register, name="register"),
    path(
        "account/login/",
        auth_views.LoginView.as_view(template_name="salon/login.html"),
        name="login",
    ),
    path(
        "account/logout/",
        auth_views.LogoutView.as_view(next_page="home"),
        name="logout",
    ),
    path("account/bookings/", views.booking_history, name="booking_history"),
    path("account/reviews/new/", views.add_review, name="add_review"),
    path("contact/", views.contact, name="contact"),
    path("dashboard/", views.dashboard, name="dashboard"),
]

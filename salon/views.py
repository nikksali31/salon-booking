import base64
import hashlib
import hmac
import json
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Avg, Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    AppointmentForm,
    ContactForm,
    CustomerRegistrationForm,
    ReviewForm,
)
from .models import (
    Appointment,
    ContactMessage,
    Coupon,
    Review,
    Service,
    ServiceCategory,
    Staff,
)


def home(request):
    categories = ServiceCategory.objects.filter(is_active=True).annotate(
        service_count=Count("services", filter=Q(services__is_active=True))
    )
    services = Service.objects.filter(is_active=True).select_related("category")[:8]
    reviews = Review.objects.filter(is_approved=True).select_related("user")[:6]
    rating = Review.objects.filter(is_approved=True).aggregate(
        average=Avg("rating"),
        count=Count("id"),
    )
    return render(
        request,
        "salon/home.html",
        {
            "categories": categories,
            "featured_services": services,
            "reviews": reviews,
            "rating": rating,
        },
    )


def services(request):
    categories = (
        ServiceCategory.objects.filter(is_active=True)
        .prefetch_related("services")
        .order_by("sort_order")
    )
    return render(request, "salon/services.html", {"categories": categories})


def about(request):
    staff_members = Staff.objects.filter(is_active=True).prefetch_related("categories")
    reviews = Review.objects.filter(is_approved=True).select_related("user")[:6]
    return render(
        request,
        "salon/about.html",
        {"staff_members": staff_members, "reviews": reviews},
    )


def staff_options(request):
    service_id = request.GET.get("service")
    coupon_code = request.GET.get("coupon", "").strip().upper()
    staff_members = Staff.objects.filter(is_active=True)
    service = None
    if service_id:
        service = Service.objects.filter(pk=service_id, is_active=True).first()
    if service:
        staff_members = staff_members.filter(
            categories=service.category,
        ).distinct()
    discount = Decimal("0.00")
    coupon_message = ""
    if service and coupon_code:
        coupon = Coupon.objects.filter(code=coupon_code).first()
        if coupon and coupon.is_valid(service.price):
            discount = coupon.discount_for(service.price)
        else:
            coupon_message = "This code is not available for the selected service."
    return JsonResponse(
        {
            "service": (
                {
                    "name": service.name,
                    "price": str(service.price),
                    "duration": service.duration_minutes,
                    "discount": str(discount),
                    "total": str(service.price - discount),
                }
                if service
                else None
            ),
            "staff": [
                {"id": member.pk, "name": member.name, "role": member.role}
                for member in staff_members.order_by("name")
            ],
            "coupon_message": coupon_message,
        }
    )


def _create_razorpay_order(appointment):
    key_id = settings.RAZORPAY_KEY_ID
    key_secret = settings.RAZORPAY_KEY_SECRET
    if not key_id or not key_secret:
        raise RuntimeError("Online payments are not configured. Choose cash or add Razorpay test keys.")

    amount_in_paise = int(appointment.total * Decimal("100"))
    payload = {
        "amount": amount_in_paise,
        "currency": "INR",
        "receipt": f"salon-{appointment.pk}",
        "notes": {"appointment_id": str(appointment.pk)},
    }
    credentials = f"{key_id}:{key_secret}".encode("utf-8")
    authorization = base64.b64encode(credentials).decode("ascii")
    request = urllib.request.Request(
        "https://api.razorpay.com/v1/orders",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Basic {authorization}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        raise RuntimeError("Razorpay could not create a payment order. Please try again or pay at the salon.") from error


def _fetch_razorpay_payment(payment_id):
    credentials = (
        f"{settings.RAZORPAY_KEY_ID}:{settings.RAZORPAY_KEY_SECRET}"
    ).encode("utf-8")
    authorization = base64.b64encode(credentials).decode("ascii")
    request = urllib.request.Request(
        "https://api.razorpay.com/v1/payments/"
        f"{urllib.parse.quote(payment_id, safe='')}",
        headers={"Authorization": f"Basic {authorization}"},
        method="GET",
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        raise RuntimeError("Could not confirm the payment with Razorpay. Please check your booking history.") from error


def _increment_coupon(coupon):
    if coupon:
        from django.db.models import F

        Coupon.objects.filter(pk=coupon.pk).update(used_count=F("used_count") + 1)


def _checkout_context(appointment, preferred_method=None):
    return {
        "appointment": appointment,
        "checkout_config": {
            "key": settings.RAZORPAY_KEY_ID,
            "amount": int(appointment.total * Decimal("100")),
            "orderId": appointment.razorpay_order_id,
            "name": "Nikora Unisex Salon",
            "description": appointment.service.name,
            "verifyUrl": reverse("payment_verify", args=[appointment.pk]),
            "cancelUrl": reverse("payment_cancel", args=[appointment.pk]),
            "historyUrl": reverse("booking_history"),
            "customerName": appointment.name,
            "customerPhone": appointment.phone,
            "preferredMethod": preferred_method,
        },
    }


@login_required
def booking(request):
    initial = {}
    requested_service = request.GET.get("service")
    if requested_service:
        initial["service"] = Service.objects.filter(
            slug=requested_service,
            is_active=True,
        ).first()

    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            service = data["service"]
            coupon = data.get("coupon")
            discount = coupon.discount_for(service.price) if coupon else Decimal("0.00")
            appointment = form.save(commit=False)
            appointment.user = request.user
            appointment.price = service.price
            appointment.discount = discount
            appointment.total = service.price - discount
            appointment.coupon = coupon
            try:
                with transaction.atomic():
                    appointment.save()
            except IntegrityError:
                form.add_error("time", "That staff member was just booked for this time. Choose another slot.")
            else:
                if appointment.payment_method == Appointment.PaymentMethod.ONLINE:
                    try:
                        order = _create_razorpay_order(appointment)
                    except RuntimeError as error:
                        appointment.status = Appointment.Status.CANCELLED
                        appointment.payment_status = Appointment.PaymentStatus.FAILED
                        appointment.save(update_fields=["status", "payment_status"])
                        form.add_error(None, str(error))
                    else:
                        appointment.razorpay_order_id = order["id"]
                        appointment.payment_status = Appointment.PaymentStatus.CREATED
                        appointment.save(
                            update_fields=["razorpay_order_id", "payment_status"]
                        )
                        return render(
                            request,
                            "salon/checkout.html",
                            _checkout_context(
                                appointment,
                                request.POST.get("online_payment_type"),
                            ),
                        )
                else:
                    appointment.payment_status = Appointment.PaymentStatus.DUE
                    appointment.save(update_fields=["payment_status"])
                    _increment_coupon(coupon)
                    return render(
                        request,
                        "salon/booking_success.html",
                        {"appointment": appointment},
                    )
    else:
        form = AppointmentForm(initial=initial)

    return render(
        request,
        "salon/booking.html",
        {
            "form": form,
            "razorpay_ready": bool(
                settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET
            ),
        },
    )


@login_required
@require_POST
def verify_payment(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        pk=appointment_id,
        user=request.user,
        payment_method=Appointment.PaymentMethod.ONLINE,
    )
    try:
        payload = json.loads(request.body.decode("utf-8"))
        order_id = payload["razorpay_order_id"]
        payment_id = payload["razorpay_payment_id"]
        signature = payload["razorpay_signature"]
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError):
        return JsonResponse({"error": "Payment response was incomplete."}, status=400)

    if order_id != appointment.razorpay_order_id:
        return JsonResponse({"error": "Payment order does not match this appointment."}, status=400)

    secret = settings.RAZORPAY_KEY_SECRET
    if not secret:
        return JsonResponse({"error": "Payment verification is not configured."}, status=503)

    signed_payload = f"{order_id}|{payment_id}".encode("utf-8")
    expected_signature = hmac.new(
        secret.encode("utf-8"),
        signed_payload,
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(expected_signature, signature):
        return JsonResponse({"error": "Payment signature could not be verified."}, status=400)

    try:
        payment = _fetch_razorpay_payment(payment_id)
    except RuntimeError as error:
        return JsonResponse({"error": str(error)}, status=502)

    expected_amount = int(appointment.total * Decimal("100"))
    if (
        payment.get("order_id") != appointment.razorpay_order_id
        or payment.get("amount") != expected_amount
        or payment.get("currency") != "INR"
    ):
        return JsonResponse({"error": "The payment details do not match this booking."}, status=400)
    if payment.get("status") != "captured":
        return JsonResponse(
            {"error": "Payment is not captured yet. Check your booking history before retrying."},
            status=409,
        )

    if appointment.payment_status != Appointment.PaymentStatus.PAID:
        appointment.payment_status = Appointment.PaymentStatus.PAID
        appointment.status = Appointment.Status.CONFIRMED
        appointment.razorpay_payment_id = payment_id
        appointment.save(
            update_fields=[
                "payment_status",
                "status",
                "razorpay_payment_id",
            ]
        )
        _increment_coupon(appointment.coupon)

    return JsonResponse({"redirect": reverse("booking_success", args=[appointment.pk])})


@login_required
@require_POST
def cancel_payment(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        pk=appointment_id,
        user=request.user,
        payment_method=Appointment.PaymentMethod.ONLINE,
    )
    if appointment.payment_status != Appointment.PaymentStatus.PAID:
        appointment.payment_status = Appointment.PaymentStatus.FAILED
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["payment_status", "status"])
    return JsonResponse({"ok": True})


@login_required
def retry_payment(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        pk=appointment_id,
        user=request.user,
        payment_method=Appointment.PaymentMethod.ONLINE,
    )
    if (
        appointment.status == Appointment.Status.CANCELLED
        and appointment.payment_status != Appointment.PaymentStatus.FAILED
    ):
        messages.error(request, "This booking was cancelled. Please make a new appointment request.")
        return redirect("booking_history")
    if appointment.payment_status == Appointment.PaymentStatus.PAID:
        return redirect("booking_success", appointment_id=appointment.pk)
    if appointment.payment_status not in {
        Appointment.PaymentStatus.FAILED,
        Appointment.PaymentStatus.CREATED,
    }:
        return redirect("booking_history")

    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        messages.error(request, "Online payment keys are not configured on this server.")
        return redirect("booking_history")

    if appointment.status == Appointment.Status.CANCELLED:
        slot_taken = Appointment.objects.filter(
            staff=appointment.staff,
            date=appointment.date,
            time=appointment.time,
            status__in=[
                Appointment.Status.PENDING,
                Appointment.Status.CONFIRMED,
                Appointment.Status.COMPLETED,
            ],
        ).exists()
        if slot_taken:
            messages.error(request, "That slot has been booked. Please create a new appointment.")
            return redirect("booking_history")

    if appointment.payment_status == Appointment.PaymentStatus.FAILED:
        try:
            order = _create_razorpay_order(appointment)
        except RuntimeError as error:
            messages.error(request, str(error))
            return redirect("booking_history")

        appointment.razorpay_order_id = order["id"]
        appointment.payment_status = Appointment.PaymentStatus.CREATED
        appointment.status = Appointment.Status.PENDING
        appointment.save(update_fields=["razorpay_order_id", "payment_status", "status"])

    return render(
        request,
        "salon/checkout.html",
        _checkout_context(appointment),
    )


@login_required
@require_POST
def cancel_booking(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        pk=appointment_id,
        user=request.user,
    )
    if appointment.payment_status == Appointment.PaymentStatus.PAID:
        messages.error(request, "Please contact the salon to cancel a booking that has been paid online.")
    elif appointment.status in {
        Appointment.Status.PENDING,
        Appointment.Status.CONFIRMED,
    }:
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["status"])
        if (
            appointment.coupon_id
            and appointment.payment_method == Appointment.PaymentMethod.CASH
        ):
            from django.db.models import F

            Coupon.objects.filter(
                pk=appointment.coupon_id,
                used_count__gt=0,
            ).update(used_count=F("used_count") - 1)
        messages.success(request, "Your appointment has been cancelled.")
    return redirect("booking_history")


@login_required
def booking_success(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        pk=appointment_id,
        user=request.user,
    )
    if (
        appointment.payment_method == Appointment.PaymentMethod.ONLINE
        and appointment.payment_status != Appointment.PaymentStatus.PAID
    ):
        return redirect("booking_history")
    return render(
        request,
        "salon/booking_success.html",
        {"appointment": appointment},
    )


@login_required
def booking_history(request):
    appointments = Appointment.objects.filter(user=request.user).select_related(
        "service",
        "service__category",
        "staff",
        "coupon",
    )
    return render(
        request,
        "salon/booking_history.html",
        {"appointments": appointments, "today": timezone.localdate()},
    )


@login_required
def add_review(request):
    if request.method == "POST":
        form = ReviewForm(request.user, request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.save()
            messages.success(request, "Thanks for sharing your review. It will appear after approval.")
            return redirect("booking_history")
    else:
        form = ReviewForm(request.user)
    return render(request, "salon/review_form.html", {"form": form})


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks for reaching out. The salon team will get back to you soon.")
            return redirect("contact")
    else:
        form = ContactForm()
    return render(request, "salon/contact.html", {"form": form})


def register(request):
    if request.user.is_authenticated:
        return redirect("booking_history")
    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("booking")
    else:
        form = CustomerRegistrationForm()
    return render(request, "salon/register.html", {"form": form})


@staff_member_required
def dashboard(request):
    today = timezone.localdate()
    appointments = Appointment.objects.select_related(
        "service",
        "staff",
        "user",
    )
    stats = {
        "today_count": appointments.filter(date=today).exclude(
            status=Appointment.Status.CANCELLED
        ).count(),
        "pending_count": appointments.filter(
            status=Appointment.Status.PENDING
        ).count(),
        "staff_count": Staff.objects.filter(is_active=True).count(),
        "service_count": Service.objects.filter(is_active=True).count(),
        "review_count": Review.objects.filter(is_approved=False).count(),
        "revenue": appointments.filter(
            payment_status=Appointment.PaymentStatus.PAID
        ).aggregate(total=Sum("total"))["total"]
        or Decimal("0.00"),
    }
    latest_appointments = appointments.order_by("-created_at")[:10]
    return render(
        request,
        "salon/dashboard.html",
        {"stats": stats, "appointments": latest_appointments},
    )

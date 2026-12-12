from datetime import timedelta

from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from .models import (
    Appointment,
    ContactMessage,
    Coupon,
    Review,
    Service,
    Staff,
)


class AppointmentForm(forms.ModelForm):
    coupon_code = forms.CharField(
        required=False,
        max_length=32,
        label="Discount code",
        widget=forms.TextInput(
            attrs={"placeholder": "e.g. WELCOME10", "autocomplete": "off"}
        ),
    )

    class Meta:
        model = Appointment
        fields = [
            "name",
            "phone",
            "service",
            "staff",
            "date",
            "time",
            "payment_method",
            "coupon_code",
            "notes",
        ]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "What should we call you?",
                    "autocomplete": "name",
                }
            ),
            "phone": forms.TelInput(
                attrs={
                    "placeholder": "+91 98765 43210",
                    "autocomplete": "tel",
                }
            ),
            "service": forms.Select(),
            "staff": forms.Select(),
            "date": forms.DateInput(
                attrs={
                    "type": "date",
                    "min": timezone.localdate().isoformat(),
                }
            ),
            "time": forms.Select(),
            "payment_method": forms.RadioSelect(),
            "notes": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Your hair goals, questions, or anything we should know",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(
            is_active=True,
            category__is_active=True,
        ).select_related("category")
        self.fields["service"].label_from_instance = (
            lambda service: f"{service.category.name} · {service.name} — ₹{service.price}"
        )
        self.fields["staff"].queryset = Staff.objects.filter(is_active=True)
        self.fields["staff"].required = True

        service_value = self.data.get("service") if self.is_bound else None
        if not service_value:
            service_value = self.initial.get("service")
        try:
            service = Service.objects.select_related("category").get(pk=service_value)
        except (Service.DoesNotExist, TypeError, ValueError):
            service = None
        if service:
            self.fields["staff"].queryset = Staff.objects.filter(
                is_active=True,
                categories=service.category,
            ).distinct()

    def clean_date(self):
        appointment_date = self.cleaned_data["date"]
        if appointment_date < timezone.localdate():
            raise ValidationError("Please choose today or a future date.")
        return appointment_date

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(character for character in phone if character.isdigit())
        if len(digits) < 8 or len(digits) > 15:
            raise ValidationError("Enter a valid phone number.")
        return phone

    def clean_coupon_code(self):
        return self.cleaned_data["coupon_code"].strip().upper()

    def clean(self):
        cleaned_data = super().clean()
        service = cleaned_data.get("service")
        staff = cleaned_data.get("staff")
        payment_method = cleaned_data.get("payment_method")
        appointment_date = cleaned_data.get("date")
        appointment_time = cleaned_data.get("time")
        coupon_code = cleaned_data.get("coupon_code")

        if service and staff and not staff.categories.filter(
            pk=service.category_id
        ).exists():
            self.add_error("staff", "Please select a staff member for this service.")

        if staff and appointment_date and appointment_time:
            # Older failed online attempts kept their pending status and blocked
            # the database's unique slot constraint. Release those abandoned holds.
            Appointment.objects.filter(
                staff=staff,
                date=appointment_date,
                time=appointment_time,
                status=Appointment.Status.PENDING,
                payment_method=Appointment.PaymentMethod.ONLINE,
                payment_status=Appointment.PaymentStatus.FAILED,
            ).update(status=Appointment.Status.CANCELLED)
            Appointment.objects.filter(
                staff=staff,
                date=appointment_date,
                time=appointment_time,
                status=Appointment.Status.PENDING,
                payment_method=Appointment.PaymentMethod.ONLINE,
                payment_status=Appointment.PaymentStatus.CREATED,
                created_at__lt=timezone.now() - timedelta(minutes=20),
            ).update(
                status=Appointment.Status.CANCELLED,
                payment_status=Appointment.PaymentStatus.FAILED,
            )
            busy_slot = Appointment.objects.filter(
                staff=staff,
                date=appointment_date,
                time=appointment_time,
            ).exclude(status=Appointment.Status.CANCELLED)
            if self.instance.pk:
                busy_slot = busy_slot.exclude(pk=self.instance.pk)
            if busy_slot.exists():
                self.add_error("time", "That staff member is already booked for this slot.")

        if (
            payment_method == Appointment.PaymentMethod.ONLINE
            and (not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET)
        ):
            self.add_error(
                "payment_method",
                "Online payment is unavailable until Razorpay keys are configured. Choose cash or contact the salon.",
            )

        if (
            payment_method == Appointment.PaymentMethod.ONLINE
            and self.data.get("online_payment_type") not in {"card", "upi"}
        ):
            self.add_error("payment_method", "Choose card or UPI QR for online payment.")

        if coupon_code and service:
            try:
                coupon = Coupon.objects.get(code=coupon_code)
            except Coupon.DoesNotExist:
                self.add_error("coupon_code", "That discount code was not found.")
            else:
                if not coupon.is_valid(service.price):
                    self.add_error(
                        "coupon_code",
                        "That discount code is expired, used up, or does not apply to this service.",
                    )
                else:
                    cleaned_data["coupon"] = coupon

        return cleaned_data


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "message"]
        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Your name", "autocomplete": "name"}
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "you@example.com",
                    "autocomplete": "email",
                }
            ),
            "phone": forms.TelInput(
                attrs={
                    "placeholder": "+91 98765 43210",
                    "autocomplete": "tel",
                }
            ),
            "message": forms.Textarea(
                attrs={"rows": 4, "placeholder": "How can we help?"}
            ),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["appointment", "rating", "comment"]
        widgets = {
            "rating": forms.Select(
                choices=[(rating, f"{rating} / 5 stars") for rating in range(5, 0, -1)]
            ),
            "comment": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Tell us about your visit"}
            ),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        reviewed = Review.objects.filter(user=user).values_list(
            "appointment_id",
            flat=True,
        )
        self.fields["appointment"].queryset = (
            Appointment.objects.filter(user=user)
            .filter(
                Q(status=Appointment.Status.COMPLETED)
                | Q(date__lt=timezone.localdate())
            )
            .exclude(pk__in=reviewed)
            .select_related("service", "staff")
        )


class CustomerRegistrationForm(UserCreationForm):
    username = forms.CharField(
        max_length=150,
        validators=[],
        help_text="",
    )
    password1 = forms.CharField(
        label="Password",
        strip=False,
        required=True,
        widget=forms.PasswordInput,
    )
    password2 = forms.CharField(
        label="Confirm password",
        strip=False,
        required=True,
        widget=forms.PasswordInput,
    )
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("The two password fields didn’t match.")
        return password2

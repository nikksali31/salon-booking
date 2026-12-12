from django.contrib import admin

from .models import (
    Appointment,
    ContactMessage,
    Coupon,
    Review,
    Service,
    ServiceCategory,
    Staff,
)


class ServiceInline(admin.TabularInline):
    model = Service
    extra = 0
    fields = ("name", "price", "duration_minutes", "is_active", "sort_order")


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    inlines = (ServiceInline,)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "duration_minutes",
        "is_active",
    )
    list_filter = ("category", "is_active")
    list_editable = ("price", "duration_minutes", "is_active")
    search_fields = ("name", "category__name")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "is_active", "joined_at")
    list_filter = ("is_active", "categories")
    list_editable = ("is_active",)
    search_fields = ("name", "role", "bio")
    filter_horizontal = ("categories",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "service",
        "staff",
        "date",
        "time",
        "total",
        "payment_method",
        "payment_status",
        "status",
    )
    list_filter = (
        "status",
        "payment_method",
        "payment_status",
        "service__category",
        "staff",
        "date",
    )
    search_fields = ("name", "phone", "user__username", "razorpay_payment_id")
    list_editable = ("status",)
    date_hierarchy = "date"
    autocomplete_fields = ("user", "service", "staff", "coupon")


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "discount_type",
        "value",
        "used_count",
        "max_uses",
        "valid_until",
        "is_active",
    )
    list_filter = ("discount_type", "is_active")
    list_editable = ("value", "is_active")
    search_fields = ("code",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("user", "appointment", "rating", "is_approved", "created_at")
    list_filter = ("is_approved", "rating", "created_at")
    list_editable = ("is_approved",)
    search_fields = ("user__username", "comment", "appointment__service__name")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "created_at")
    search_fields = ("name", "email", "phone", "message")
    readonly_fields = ("created_at",)

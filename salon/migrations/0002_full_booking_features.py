from decimal import Decimal

import django.conf
import django.core.validators
import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


CATEGORIES = [
    {
        "slug": "hair-services",
        "name": "Hair Services",
        "description": "Cuts, styling, treatments and colour for every hair goal.",
        "image_url": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1000&q=85",
        "sort_order": 1,
    },
    {
        "slug": "beard-grooming",
        "name": "Beard & Grooming",
        "description": "Sharp beard and moustache grooming, made personal.",
        "image_url": "https://images.unsplash.com/photo-1605497788044-5a32c7078486?auto=format&fit=crop&w=1000&q=85",
        "sort_order": 2,
    },
    {
        "slug": "skin-care",
        "name": "Skin Care",
        "description": "Facials and skin treatments for a fresh, rested feel.",
        "image_url": "https://images.unsplash.com/photo-1600948836101-f9ffda59d250?auto=format&fit=crop&w=1000&q=85",
        "sort_order": 3,
    },
    {
        "slug": "hand-foot-care",
        "name": "Hand & Foot Care",
        "description": "Manicure, pedicure and spa care from hands to feet.",
        "image_url": "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=1000&q=85",
        "sort_order": 4,
    },
    {
        "slug": "massage-services",
        "name": "Massage Services",
        "description": "Restorative head, hair oil and shoulder massage rituals.",
        "image_url": "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=1000&q=85",
        "sort_order": 5,
    },
    {
        "slug": "hair-removal",
        "name": "Hair Removal",
        "description": "Waxing and threading services with care and comfort.",
        "image_url": "https://images.unsplash.com/photo-1516975080664-ed2fc6a32937?auto=format&fit=crop&w=1000&q=85",
        "sort_order": 6,
    },
    {
        "slug": "makeup-services",
        "name": "Makeup Services",
        "description": "Event-ready looks and makeup for your special moments.",
        "image_url": "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?auto=format&fit=crop&w=1000&q=85",
        "sort_order": 7,
    },
    {
        "slug": "special-packages",
        "name": "Special Packages",
        "description": "Curated combinations and complete occasion packages.",
        "image_url": "https://images.unsplash.com/photo-1519741497674-611481863552?auto=format&fit=crop&w=1000&q=85",
        "sort_order": 8,
    },
]

SERVICES = [
    ("hair-services", "Haircut", "haircut", "500", 45),
    ("hair-services", "Hair Styling", "hair-styling", "600", 45),
    ("hair-services", "Hair Wash", "hair-wash", "250", 20),
    ("hair-services", "Hair Spa", "hair-spa", "1200", 60),
    ("hair-services", "Hair Smoothening", "hair-smoothening", "3500", 180),
    ("hair-services", "Hair Straightening", "hair-straightening", "3000", 150),
    ("hair-services", "Hair Coloring", "hair-coloring", "2200", 120),
    ("hair-services", "Hair Highlights", "hair-highlights", "3500", 150),
    ("beard-grooming", "Beard Trim", "beard-trim", "250", 20),
    ("beard-grooming", "Beard Styling", "beard-styling", "350", 30),
    ("beard-grooming", "Clean Shave", "clean-shave", "200", 25),
    ("beard-grooming", "Moustache Styling", "moustache-styling", "150", 15),
    ("beard-grooming", "Beard Coloring", "beard-coloring", "600", 45),
    ("skin-care", "Basic Facial", "basic-facial", "1200", 60),
    ("skin-care", "Gold Facial", "gold-facial", "1800", 75),
    ("skin-care", "Deep Cleansing", "deep-cleansing", "1000", 50),
    ("skin-care", "Face Cleanup", "face-cleanup", "600", 35),
    ("skin-care", "De-Tan Treatment", "de-tan-treatment", "700", 40),
    ("hand-foot-care", "Manicure", "manicure", "500", 45),
    ("hand-foot-care", "Pedicure", "pedicure", "700", 55),
    ("hand-foot-care", "Nail Cleaning", "nail-cleaning", "350", 30),
    ("hand-foot-care", "Foot Spa", "foot-spa", "800", 50),
    ("massage-services", "Head Massage", "head-massage", "500", 30),
    ("massage-services", "Hair Oil Massage", "hair-oil-massage", "700", 45),
    ("massage-services", "Shoulder Massage", "shoulder-massage", "600", 30),
    ("massage-services", "Relaxation Massage", "relaxation-massage", "1000", 60),
    ("hair-removal", "Face Waxing", "face-waxing", "300", 25),
    ("hair-removal", "Full Body Waxing", "full-body-waxing", "2500", 120),
    ("hair-removal", "Threading", "threading", "100", 15),
    ("makeup-services", "Party Makeup", "party-makeup", "4000", 90),
    ("makeup-services", "Bridal Makeup", "bridal-makeup", "15000", 180),
    ("makeup-services", "Engagement Makeup", "engagement-makeup", "8000", 120),
    ("makeup-services", "Hairstyle for Events", "event-hairstyle", "1500", 60),
    ("special-packages", "Haircut + Beard Combo", "haircut-beard-combo", "700", 60),
    ("special-packages", "Facial + Cleanup Combo", "facial-cleanup-combo", "1500", 90),
    ("special-packages", "Grooming Package", "grooming-package", "2000", 120),
    ("special-packages", "Premium Wedding Package", "premium-wedding-package", "25000", 300),
]

STAFF = [
    {
        "name": "Aarav Patel",
        "role": "Senior Barber & Stylist",
        "photo_url": "https://images.unsplash.com/photo-1593702295094-aea7c2c0f7a7?auto=format&fit=crop&w=800&q=85",
        "categories": ["hair-services", "beard-grooming", "special-packages"],
    },
    {
        "name": "Mira Shah",
        "role": "Hair Colour Artist",
        "photo_url": "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=800&q=85",
        "categories": ["hair-services", "special-packages"],
    },
    {
        "name": "Zoya Khan",
        "role": "Beauty & Skin Specialist",
        "photo_url": "https://images.unsplash.com/photo-1595476108010-b4d1f102b1b1?auto=format&fit=crop&w=800&q=85",
        "categories": ["skin-care", "hand-foot-care", "massage-services", "hair-removal", "makeup-services"],
    },
    {
        "name": "Rohan Desai",
        "role": "Grooming & Occasion Stylist",
        "photo_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=800&q=85",
        "categories": ["hair-services", "beard-grooming", "massage-services", "makeup-services", "special-packages"],
    },
]


def seed_catalogue_and_staff(apps, schema_editor):
    Category = apps.get_model("salon", "ServiceCategory")
    Service = apps.get_model("salon", "Service")
    StaffMember = apps.get_model("salon", "Staff")
    Coupon = apps.get_model("salon", "Coupon")
    Appointment = apps.get_model("salon", "Appointment")

    categories = {}
    for category_data in CATEGORIES:
        category, _ = Category.objects.get_or_create(
            slug=category_data["slug"],
            defaults=category_data,
        )
        categories[category_data["slug"]] = category

    services = {}
    for category_slug, name, slug, price, duration in SERVICES:
        service, _ = Service.objects.get_or_create(
            slug=slug,
            defaults={
                "category": categories[category_slug],
                "name": name,
                "price": Decimal(price),
                "duration_minutes": duration,
            },
        )
        services[slug] = service

    for staff_data in STAFF:
        staff_member, _ = StaffMember.objects.get_or_create(
            name=staff_data["name"],
            defaults={
                "role": staff_data["role"],
                "photo_url": staff_data["photo_url"],
            },
        )
        staff_member.categories.set(
            [categories[slug] for slug in staff_data["categories"]]
        )

    Coupon.objects.get_or_create(
        code="WELCOME10",
        defaults={
            "discount_type": "percent",
            "value": Decimal("10.00"),
            "minimum_order": Decimal("0.00"),
            "is_active": True,
        },
    )

    old_service_map = {
        "cut": "haircut",
        "colour": "hair-coloring",
        "care": "hair-spa",
    }
    for appointment in Appointment.objects.all().iterator():
        slug = old_service_map.get(appointment.legacy_service, "haircut")
        service = services[slug]
        appointment.service_id = service.pk
        appointment.price = service.price
        appointment.total = service.price
        appointment.save(update_fields=["service", "price", "total"])


class Migration(migrations.Migration):
    dependencies = [
        ("salon", "0001_initial"),
        migrations.swappable_dependency(django.conf.settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ServiceCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True)),
                ("slug", models.SlugField(max_length=100, unique=True)),
                ("description", models.TextField(blank=True)),
                ("image_url", models.URLField(blank=True, max_length=500)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["sort_order", "name"], "verbose_name_plural": "service categories"},
        ),
        migrations.CreateModel(
            name="Service",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("slug", models.SlugField(max_length=120, unique=True)),
                ("description", models.TextField(blank=True)),
                ("price", models.DecimalField(decimal_places=2, max_digits=8)),
                ("duration_minutes", models.PositiveSmallIntegerField(default=30)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="services", to="salon.servicecategory")),
            ],
            options={"ordering": ["category__sort_order", "sort_order", "name"]},
        ),
        migrations.CreateModel(
            name="Staff",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("role", models.CharField(max_length=100)),
                ("bio", models.TextField(blank=True)),
                ("photo_url", models.URLField(blank=True, max_length=500)),
                ("is_active", models.BooleanField(default=True)),
                ("joined_at", models.DateField(default=django.utils.timezone.localdate)),
                ("categories", models.ManyToManyField(blank=True, related_name="staff_members", to="salon.servicecategory")),
            ],
            options={"ordering": ["name"], "verbose_name_plural": "staff"},
        ),
        migrations.CreateModel(
            name="Coupon",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=32, unique=True)),
                ("discount_type", models.CharField(choices=[("percent", "Percentage"), ("fixed", "Fixed amount")], default="percent", max_length=10)),
                ("value", models.DecimalField(decimal_places=2, max_digits=8)),
                ("minimum_order", models.DecimalField(decimal_places=2, default=Decimal("0.00"), max_digits=8)),
                ("valid_from", models.DateField(blank=True, null=True)),
                ("valid_until", models.DateField(blank=True, null=True)),
                ("max_uses", models.PositiveIntegerField(blank=True, null=True)),
                ("used_count", models.PositiveIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["code"]},
        ),
        migrations.RenameField(
            model_name="appointment",
            old_name="service",
            new_name="legacy_service",
        ),
        migrations.AddField(
            model_name="appointment",
            name="service",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="appointments", to="salon.service"),
        ),
        migrations.AddField(
            model_name="appointment",
            name="user",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="salon_appointments", to=django.conf.settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name="appointment",
            name="staff",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="appointments", to="salon.staff"),
        ),
        migrations.AddField(
            model_name="appointment",
            name="payment_method",
            field=models.CharField(choices=[("cash", "Pay at salon"), ("online", "Pay online")], default="cash", max_length=10),
        ),
        migrations.AddField(
            model_name="appointment",
            name="payment_status",
            field=models.CharField(choices=[("due", "Payment due"), ("created", "Online payment started"), ("paid", "Paid"), ("failed", "Payment failed"), ("refunded", "Refunded")], default="due", max_length=10),
        ),
        migrations.AddField(
            model_name="appointment",
            name="price",
            field=models.DecimalField(decimal_places=2, default=Decimal("0.00"), max_digits=8),
        ),
        migrations.AddField(
            model_name="appointment",
            name="discount",
            field=models.DecimalField(decimal_places=2, default=Decimal("0.00"), max_digits=8),
        ),
        migrations.AddField(
            model_name="appointment",
            name="total",
            field=models.DecimalField(decimal_places=2, default=Decimal("0.00"), max_digits=8),
        ),
        migrations.AddField(
            model_name="appointment",
            name="coupon",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="appointments", to="salon.coupon"),
        ),
        migrations.AddField(
            model_name="appointment",
            name="razorpay_order_id",
            field=models.CharField(blank=True, max_length=64),
        ),
        migrations.AddField(
            model_name="appointment",
            name="razorpay_payment_id",
            field=models.CharField(blank=True, max_length=64),
        ),
        migrations.AlterField(
            model_name="appointment",
            name="status",
            field=models.CharField(choices=[("pending", "Pending confirmation"), ("confirmed", "Confirmed"), ("completed", "Completed"), ("cancelled", "Cancelled")], default="pending", max_length=12),
        ),
        migrations.RunPython(seed_catalogue_and_staff, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="appointment",
            name="service",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="appointments", to="salon.service"),
        ),
        migrations.RemoveField(
            model_name="appointment",
            name="legacy_service",
        ),
        migrations.CreateModel(
            name="Review",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("rating", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)])),
                ("comment", models.TextField(max_length=1200)),
                ("is_approved", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("appointment", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="review", to="salon.appointment")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="salon_reviews", to=django.conf.settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddConstraint(
            model_name="appointment",
            constraint=models.UniqueConstraint(
                condition=models.Q(status__in=["pending", "confirmed", "completed"]),
                fields=("staff", "date", "time"),
                name="unique_staff_appointment_slot",
            ),
        ),
    ]

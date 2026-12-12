from django.db import migrations


CATEGORY_PHOTOS = {
    "hair-services": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1000&q=85",
    "beard-grooming": "https://images.unsplash.com/photo-1605497788044-5a32c7078486?auto=format&fit=crop&w=1000&q=85",
    "skin-care": "https://images.unsplash.com/photo-1600948836101-f9ffda59d250?auto=format&fit=crop&w=1000&q=85",
    "hand-foot-care": "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=1000&q=85",
    "massage-services": "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=1000&q=85",
    "hair-removal": "https://images.unsplash.com/photo-1516975080664-ed2fc6a32937?auto=format&fit=crop&w=1000&q=85",
    "makeup-services": "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?auto=format&fit=crop&w=1000&q=85",
    "special-packages": "https://images.unsplash.com/photo-1519741497674-611481863552?auto=format&fit=crop&w=1000&q=85",
}

STAFF_PHOTOS = {
    "Aarav Patel": "https://images.unsplash.com/photo-1593702295094-aea7c2c0f7a7?auto=format&fit=crop&w=800&q=85",
    "Mira Shah": "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=800&q=85",
    "Zoya Khan": "https://images.unsplash.com/photo-1595476108010-b4d1f102b1b1?auto=format&fit=crop&w=800&q=85",
    "Rohan Desai": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=800&q=85",
}


def replace_photo_sources(apps, schema_editor):
    ServiceCategory = apps.get_model("salon", "ServiceCategory")
    Staff = apps.get_model("salon", "Staff")

    for slug, image_url in CATEGORY_PHOTOS.items():
        ServiceCategory.objects.filter(slug=slug).update(image_url=image_url)

    for name, photo_url in STAFF_PHOTOS.items():
        Staff.objects.filter(name=name).update(photo_url=photo_url)


class Migration(migrations.Migration):
    dependencies = [("salon", "0003_alter_appointment_options")]

    operations = [
        migrations.RunPython(
            replace_photo_sources,
            migrations.RunPython.noop,
        )
    ]

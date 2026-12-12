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


def add_photos(apps, schema_editor):
    ServiceCategory = apps.get_model("salon", "ServiceCategory")
    for slug, image_url in CATEGORY_PHOTOS.items():
        ServiceCategory.objects.filter(slug=slug).update(image_url=image_url)


def clear_photos(apps, schema_editor):
    ServiceCategory = apps.get_model("salon", "ServiceCategory")
    ServiceCategory.objects.filter(slug__in=CATEGORY_PHOTOS).update(image_url="")


class Migration(migrations.Migration):
    dependencies = [("salon", "0005_clear_photo_urls")]

    operations = [migrations.RunPython(add_photos, clear_photos)]

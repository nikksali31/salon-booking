from django.db import migrations


OLD_PHOTOS = {
    "skin-care": "https://images.unsplash.com/photo-1600948836101-f9ffda59d250?auto=format&fit=crop&w=1000&q=85",
    "hand-foot-care": "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=1000&q=85",
    "hair-removal": "https://images.unsplash.com/photo-1516975080664-ed2fc6a32937?auto=format&fit=crop&w=1000&q=85",
}

NEW_PHOTOS = {
    "skin-care": "https://images.unsplash.com/photo-1741136253270-0f39741b9eb3?auto=format&fit=crop&w=1000&q=85",
    "hand-foot-care": "https://images.unsplash.com/photo-1632345031435-8727f6897d53?auto=format&fit=crop&w=1000&q=85",
    "hair-removal": "https://images.pexels.com/photos/35103884/pexels-photo-35103884/free-photo-of-close-up-of-waxing-procedure-in-salon.jpeg?auto=compress&dpr=1&h=750&w=1260",
}


def set_photos(apps, schema_editor, photos):
    ServiceCategory = apps.get_model("salon", "ServiceCategory")
    for slug, image_url in photos.items():
        ServiceCategory.objects.filter(slug=slug).update(image_url=image_url)


def forwards(apps, schema_editor):
    set_photos(apps, schema_editor, NEW_PHOTOS)


def backwards(apps, schema_editor):
    set_photos(apps, schema_editor, OLD_PHOTOS)


class Migration(migrations.Migration):
    dependencies = [("salon", "0006_add_service_category_photos")]

    operations = [migrations.RunPython(forwards, backwards)]

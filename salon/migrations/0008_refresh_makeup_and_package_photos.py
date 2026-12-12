from django.db import migrations


OLD_PHOTOS = {
    "makeup-services": "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?auto=format&fit=crop&w=1000&q=85",
    "special-packages": "https://images.unsplash.com/photo-1519741497674-611481863552?auto=format&fit=crop&w=1000&q=85",
}

NEW_PHOTOS = {
    "makeup-services": "https://images.unsplash.com/photo-1512206375328-39c0d295e698?auto=format&fit=crop&w=1000&q=85",
    "special-packages": "https://images.unsplash.com/photo-1660325845072-98e3bf716660?auto=format&fit=crop&w=1000&q=85",
}


def update_photos(apps, photos):
    ServiceCategory = apps.get_model("salon", "ServiceCategory")
    for slug, image_url in photos.items():
        ServiceCategory.objects.filter(slug=slug).update(image_url=image_url)


def forwards(apps, schema_editor):
    update_photos(apps, NEW_PHOTOS)


def backwards(apps, schema_editor):
    update_photos(apps, OLD_PHOTOS)


class Migration(migrations.Migration):
    dependencies = [("salon", "0007_refresh_selected_category_photos")]

    operations = [migrations.RunPython(forwards, backwards)]

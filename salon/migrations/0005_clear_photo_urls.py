from django.db import migrations


def clear_photo_urls(apps, schema_editor):
    ServiceCategory = apps.get_model("salon", "ServiceCategory")
    Staff = apps.get_model("salon", "Staff")
    ServiceCategory.objects.update(image_url="")
    Staff.objects.update(photo_url="")


class Migration(migrations.Migration):
    dependencies = [("salon", "0004_replace_indian_photo_sources")]

    operations = [migrations.RunPython(clear_photo_urls, migrations.RunPython.noop)]

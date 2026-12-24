from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations


def update_objects_photo(apps, schema_editor):
    db = schema_editor.connection.alias
    pages = apps.get_model('core', 'Page').objects.using(db)
    page = pages.filter(slug='obekty').first()
    if page is None:
        return

    path = Path(settings.BASE_DIR) / 'static' / 'img' / 'objects-plant-hero.jpg'
    with path.open('rb') as source:
        page.photo.save(path.name, File(source), save=False)
    page.save(using=db, update_fields=['photo'])


class Migration(migrations.Migration):
    dependencies = [('core', '0027_update_contacts_photo_and_paving')]
    operations = [migrations.RunPython(update_objects_photo, migrations.RunPython.noop)]

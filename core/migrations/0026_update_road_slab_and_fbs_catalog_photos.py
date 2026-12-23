from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations


def update_catalog_photos(apps, schema_editor):
    db = schema_editor.connection.alias
    groups = apps.get_model('catalog', 'ZhbiGroup').objects.using(db)
    photo_directory = Path(settings.BASE_DIR) / 'static' / 'img' / 'zhbi'
    photos = {
        'plity-dorozhnye': 'road-slab-white-catalog.jpg',
        'fbs-bloki': 'fbs-white-catalog.jpg',
    }
    for group in groups.filter(slug__in=photos):
        filename = photos[group.slug]
        with (photo_directory / filename).open('rb') as source:
            group.photo.save(filename, File(source), save=False)
        group.save(using=db, update_fields=['photo'])


class Migration(migrations.Migration):
    dependencies = [('core', '0025_update_heating_tray_catalog_photo')]
    operations = [migrations.RunPython(update_catalog_photos, migrations.RunPython.noop)]

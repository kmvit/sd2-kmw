from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations


def update_heating_tray_photo(apps, schema_editor):
    db = schema_editor.connection.alias
    groups = apps.get_model('catalog', 'ZhbiGroup').objects.using(db)
    group = groups.filter(slug='lotki-teplotrass').first()
    if group is None:
        return

    path = Path(settings.BASE_DIR) / 'static' / 'img' / 'zhbi' / 'heating-tray-lk-300-60-30.jpg'
    with path.open('rb') as source:
        group.photo.save(path.name, File(source), save=False)
    group.save(using=db, update_fields=['photo'])


class Migration(migrations.Migration):
    dependencies = [('core', '0024_update_zhbi_catalog_photos')]
    operations = [migrations.RunPython(update_heating_tray_photo, migrations.RunPython.noop)]

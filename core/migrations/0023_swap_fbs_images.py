from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations


def update_fbs_thumbnail(apps, schema_editor):
    db = schema_editor.connection.alias
    groups = apps.get_model('catalog', 'ZhbiGroup').objects.using(db)
    group = groups.filter(slug='fbs-bloki').first()
    if group is None:
        return

    path = Path(settings.BASE_DIR) / 'static' / 'img' / 'zhbi' / 'fbs-hero.jpg'
    with path.open('rb') as source:
        group.photo.save('fbs-six-blocks.jpg', File(source), save=False)
    group.save(using=db, update_fields=['photo'])


class Migration(migrations.Migration):
    dependencies = [('core', '0022_update_zhbi_catalog_and_capacity')]
    operations = [migrations.RunPython(update_fbs_thumbnail, migrations.RunPython.noop)]

from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations


CATALOG_PHOTOS = {
    'fundamenty-teplic': 'greenhouse-foundations-catalog.jpg',
    'parkovochnye-ogranichiteli': 'parking-stops-catalog.jpg',
    'fundamenty-dorozhnyh-znakov': 'road-sign-foundations-catalog.jpg',
    'lotki-teleskopicheskie': 'telescopic-trays-catalog.jpg',
    'plity-perekrytiya-teplotrass': 'heating-cover-slabs-catalog.jpg',
    'plity-dnishcha-kolodca': 'well-bottom-slabs-catalog.jpg',
    'kolca-kolodcev': 'well-rings-catalog.jpg',
    'plity-dorozhnye': 'road-slabs-catalog.jpg',
    'plity-perekrytiya-kolodca': 'well-cover-slabs-catalog.jpg',
    'lotki-teplotrass': 'heating-trays-catalog.jpg',
}


def update_catalog_photos(apps, schema_editor):
    db = schema_editor.connection.alias
    groups = apps.get_model('catalog', 'ZhbiGroup').objects.using(db)
    photo_directory = Path(settings.BASE_DIR) / 'static' / 'img' / 'zhbi'
    for group in groups.filter(slug__in=CATALOG_PHOTOS):
        filename = CATALOG_PHOTOS[group.slug]
        with (photo_directory / filename).open('rb') as source:
            group.photo.save(filename, File(source), save=False)
        group.save(using=db, update_fields=['photo'])


class Migration(migrations.Migration):
    dependencies = [('core', '0023_swap_fbs_images')]
    operations = [migrations.RunPython(update_catalog_photos, migrations.RunPython.noop)]

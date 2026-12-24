from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations
from django.db.models import F


def update_contacts_and_paving(apps, schema_editor):
    db = schema_editor.connection.alias
    pages = apps.get_model('core', 'Page').objects.using(db)
    page = pages.filter(slug='kontakty').first()
    if page is not None:
        photo = Path(settings.BASE_DIR) / 'static' / 'img' / 'contacts-plant-office.jpg'
        with photo.open('rb') as source:
            page.photo.save(photo.name, File(source), save=False)
        page.save(using=db, update_fields=['photo'])

    models = apps.get_model('catalog', 'PavingModel').objects.using(db)
    for size, per_pack, pallet_weight in [
        ('100 × 100', '13,2 м²', '1,2 т'),
        ('200 × 200', '14,4 м²', '1,3 т'),
    ]:
        title = f'Квадрат {size}'
        thick = models.filter(title=title, thickness='60 мм').first()
        if thick is None:
            continue
        order = thick.order + 1
        models.filter(order__gte=order).exclude(title=title, thickness='40 мм').update(
            order=F('order') + 1,
        )
        models.update_or_create(title=title, thickness='40 мм', defaults={
            'size': size, 'per_pack': per_pack, 'pallet_weight': pallet_weight,
            'price': None, 'price_label': 'Договорная', 'price_prefix': '',
            'order': order, 'published': True,
        })


class Migration(migrations.Migration):
    dependencies = [('core', '0026_update_road_slab_and_fbs_catalog_photos')]
    operations = [migrations.RunPython(update_contacts_and_paving, migrations.RunPython.noop)]

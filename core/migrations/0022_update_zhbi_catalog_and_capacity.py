from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations
from django.db.models import Value
from django.db.models.functions import Replace


def update_catalog_and_capacity(apps, schema_editor):
    db = schema_editor.connection.alias
    groups = apps.get_model('catalog', 'ZhbiGroup').objects.using(db)
    items = apps.get_model('catalog', 'ZhbiItem').objects.using(db)
    cards = apps.get_model('core', 'Card').objects.using(db)

    for slug, filename in [
        ('fbs-bloki', 'fbs-catalog.jpg'),
        ('lotki-prikromochnye', 'edge-trays-catalog.jpg'),
    ]:
        group = groups.filter(slug=slug).first()
        if group is not None:
            path = Path(settings.BASE_DIR) / 'static' / 'img' / 'zhbi' / filename
            with path.open('rb') as source:
                group.photo.save(filename, File(source), save=False)
            group.save(using=db, update_fields=['photo'])

    alley = items.filter(group__slug='bordyury', title='Тротуарный (аллейный)', published=True)
    last = alley.order_by('order', 'pk').last()
    if last:
        alley.exclude(pk=last.pk).update(published=False)
    items.filter(group__slug='bordyury', title='Тротуарный (шарнирный)').update(
        concrete_class='В22,5',
    )

    items.filter(group__slug='kolca-kolodcev', title__in=('КС 20-6', 'КС 20-9')).update(
        published=False,
    )
    groups.filter(slug='kolca-kolodcev').update(
        kinds_label='7 видов',
        summary=Replace('summary', Value('9 типоразмеров'), Value('7 типоразмеров')),
        seo_description=Replace('seo_description', Value('9 типоразмеров'), Value('7 типоразмеров')),
    )

    objects = cards.filter(page__slug='obekty')
    objects.filter(section='capacity', title='Пиковая отгрузка').update(
        value='1500',
        text='Дублирующие смесители позволяют выдавать до двух тысяч кубов в сутки — '
             'этого хватает на непрерывную заливку крупных монолитных конструкций.',
    )
    objects.filter(section='capacity', title='Запас цемента в силосах').update(value='5000')
    objects.filter(section='bar', title='До', value='1000 м³ бетона в день').update(
        value='1500 м³ бетона в день',
    )


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0021_mineral_powder_page'),
        ('catalog', '0011_retire_large_well_slabs'),
    ]
    operations = [migrations.RunPython(update_catalog_and_capacity, migrations.RunPython.noop)]

from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations


PAGE = {'admin_title': 'Минеральный порошок',
 'h1': 'Минеральный порошок и известняковая мука',
 'subtitle': 'Собственное производство минерального порошка МП-1 и МП-2, муки известняковой '
             'фракции 0–0,16 мм — ГОСТ 32761-2014.',
 'seo_title': 'Минеральный порошок МП-1 и МП-2 в Пятигорске — «Стройдеталь-2»',
 'seo_description': 'Собственное производство минерального порошка МП-1 и МП-2, муки '
                    'известняковой фракции 0–0,16 мм — ГОСТ 32761-2014.'}

ABOUT = {'stamp': 'Производство и поставка',
 'title': 'Применение и доставка',
 'lead': '',
 'note': '<p>Фасуем в биг-бэги.</p><p>Минеральный порошок и известняковая мука применяются в '
         'дорожном строительстве, при производстве сухих строительных смесей, кровельных '
         'материалов, резины и пластмасс.</p><p>Собственный автопарк для перевозки '
         'минерального порошка.</p>',
 'order': 10}

DIRECTION = {'title': 'Минеральный порошок',
 'text': 'Собственное производство минерального порошка МП-1 и МП-2, муки известняковой '
         'фракции 0–0,16 мм — ГОСТ 32761-2014. Фасуем в биг-бэги. Минеральный порошок и '
         'известняковая мука применяются в дорожном строительстве, при производстве сухих '
         'строительных смесей, кровельных материалов, резины и пластмасс. Собственный автопарк '
         'для перевозки минерального порошка.',
 'chips': 'МП-1 и МП-2; Фасовка в биг-бэги',
 'price_value': 'от 3490 ₽',
 'price_note': 'за тонну',
 'link_label': 'Смотреть прайс →'}

HOME = {'title': 'Пять производств<br>на одной площадке',
 'lead': 'Бетон, железобетон, асфальт, минеральный порошок и инертные материалы — из одних рук '
         'и с одним паспортом качества. Цены зависят от объёма и адреса доставки, поэтому '
         'считаем по запросу — в течение рабочего дня.'}

EQUIPMENT_LEAD = ('Мы купили один из самых оснащённых комплексов шведского концерна Sandvik — оборудование '
 'разрабатывалось в Швеции под наше техническое задание. Щебень и песок с карьера '
 'соответствуют требованиям мировых стандартов.')

def attach_photo(instance, db):
    if not instance.photo:
        path = Path(settings.BASE_DIR) / 'static/img/mineral-powder-plant.jpg'
        with path.open('rb') as source:
            instance.photo.save(path.name, File(source), save=False)
        instance.save(using=db, update_fields=['photo'])


def add_mineral_powder(apps, schema_editor):
    db = schema_editor.connection.alias
    pages = apps.get_model('core', 'Page').objects.using(db)
    sections = apps.get_model('core', 'Section').objects.using(db)
    directions = apps.get_model('catalog', 'Direction').objects.using(db)
    cards = apps.get_model('core', 'Card').objects.using(db)

    page, _ = pages.get_or_create(slug='mineral_powder', defaults=PAGE)
    attach_photo(page, db)
    sections.get_or_create(page=page, key='about', defaults=ABOUT)
    sections.filter(page__slug='home', key='products').update(**HOME)
    sections.filter(page__slug='karer', key='equipment', lead__contains='минерального порошка').update(
        lead=EQUIPMENT_LEAD,
    )
    cards.filter(page__slug='karer', section__in=('bar', 'why')).filter(
        title__in=('Минпорошок', 'МП-1 и МП-2 в наличии'),
    ).update(published=False)

    asphalt_order = directions.filter(url_name='asfalt').values_list('order', flat=True).first()
    direction, _ = directions.get_or_create(url_name='mineral_powder', defaults={
        **DIRECTION, 'order': 31 if asphalt_order is None else asphalt_order + 1,
    })
    attach_photo(direction, db)
    directions.filter(url_name='karer', price_value='от 275 ₽').update(price_value='от 345 ₽')
    for quarry in pages.filter(slug='karer', seo_description__contains='ЩПС от 275 ₽/т'):
        quarry.seo_description = quarry.seo_description.replace('ЩПС от 275 ₽/т', 'ЩПС от 345 ₽/т')
        quarry.save(using=db, update_fields=['seo_description'])


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0020_sales_dispatch_schedule'),
        ('catalog', '0010_quarry_prices'),
    ]
    operations = [migrations.RunPython(add_mineral_powder, migrations.RunPython.noop)]

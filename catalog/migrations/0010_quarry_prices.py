from django.db import migrations


QUARRY_PRICES = [
    ('Щебень', '5–10 мм', 490),
    ('Щебень', '5–20 мм', 520),
    ('Щебень', '10–15 мм', 610),
    ('Щебень', '15–20 мм', 610),
    ('Песок из отсевов дробления', '0,16–5 мм', 530),
    ('Песок природный', '0,16–5 мм', 610),
    ('Песок тонкий', '0–5 мм', 530),
    ('Щебёночно-песчаная смесь', '0–10 мм', 345),
]


def set_quarry_prices(apps, schema_editor):
    aggregates = apps.get_model('catalog', 'Aggregate').objects.using(schema_editor.connection.alias)
    for title, fraction, price in QUARRY_PRICES:
        aggregates.filter(title=title, fraction=fraction).update(price=price, price_prefix='от')

    for old_title, new_title in [
        ('Минеральный порошок МП-1', 'Минеральный порошок МП-1 активированный'),
        ('Минеральный порошок МП-2', 'Минеральный порошок МП-2 неактивированный'),
    ]:
        if not aggregates.filter(title=new_title, fraction='—').exists():
            aggregates.filter(title=old_title, fraction='—').update(title=new_title)
        else:
            aggregates.filter(title=old_title, fraction='—').update(published=False)

    powders = [
        ('Минеральный порошок МП-1 активированный', 4100),
        ('Минеральный порошок МП-1 неактивированный', 3490),
        ('Минеральный порошок МП-2 неактивированный', 3490),
    ]
    for order, (title, price) in enumerate(powders, 9):
        aggregates.update_or_create(title=title, fraction='—', defaults={
            'group': 'Минеральный порошок · ГОСТ 32761-2014',
            'gost': '32761-2014', 'spec': 'Для асфальтобетонных смесей, в наличии',
            'price': price, 'price_prefix': '', 'order': order * 10, 'published': True,
        })

    for order, (title, price) in enumerate([
        ('Мука известняковая', 4049),
        ('Мука известняковая в биг-бэге', 4549),
    ], 12):
        aggregates.update_or_create(title=title, fraction='0–0,16 мм', defaults={
            'group': 'Известняковая мука', 'gost': '—', 'spec': '—',
            'price': price, 'price_prefix': '', 'order': order * 10, 'published': True,
        })


class Migration(migrations.Migration):
    dependencies = [('catalog', '0009_zhbi_order_unit')]
    operations = [migrations.RunPython(set_quarry_prices, migrations.RunPython.noop)]

from django.db import migrations


def update_output(apps, schema_editor):
    Card = apps.get_model('core', 'Card')
    cards = Card.objects.using(schema_editor.connection.alias)
    cards.filter(
        page__slug='home', section='hero',
        title='Выпуск бетона и раствора', value='150 000 м³ / год',
    ).update(value='250 000 м³ / год')
    cards.filter(
        page__slug='obekty', section='bar',
        title='Выпуск', value='150 000 м³ в год',
    ).update(value='250 000 м³ в год')


class Migration(migrations.Migration):
    dependencies = [('core', '0018_update_home_delivery_photo')]
    operations = [migrations.RunPython(update_output, migrations.RunPython.noop)]

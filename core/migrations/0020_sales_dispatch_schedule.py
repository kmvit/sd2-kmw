from django.db import migrations, models


SALES_PHONES = '+7 928 821-72-11, +7 928 821-72-02'
DISPATCH_PHONES = '+7 928 821-72-13, +7 928 266-96-03'
SALES_HOURS = 'пн–пт 8:00–17:00 · сб 8:00–15:00'
OLD_FAQ = ('Не нашли свой вопрос — позвоните в отдел продаж: '
           '+7 928 821-72-11, пн–сб с 8:00 до 16:30.')
NEW_FAQ = ('Не нашли свой вопрос — позвоните в отдел продаж: '
           '+7 928 821-72-11, пн–пт 8:00–17:00, сб 8:00–15:00.')


def update_contact_details(apps, schema_editor):
    alias = schema_editor.connection.alias
    settings = apps.get_model('core', 'SiteSettings').objects.using(alias)
    schedules = apps.get_model('content', 'WorkSchedule').objects.using(alias)
    sections = apps.get_model('core', 'Section').objects.using(alias)

    settings.filter(work_hours='пн–сб, 8:00–16:30').update(work_hours=SALES_HOURS)
    settings.filter(phone_note='Отдел продаж · пн–сб').update(
        phone_note='Отдел продаж · пн–пт 8:00–17:00, сб 8:00–15:00')
    schedules.filter(title='Отдел продаж', weekdays='8:00 — 16:30',
                     phone='+7 928 821-72-11').update(
        weekdays='пн–пт 8:00–17:00 · сб 8:00–15:00', phone=SALES_PHONES)
    schedules.filter(title='Производство', phone='+7 928 821-72-02').update(
        phone='+7 928 821-72-11')
    schedules.filter(title='Отгрузка изделий', weekdays='9:00 — 16:00',
                     phone='+7 928 821-72-02').update(
        weekdays='пн–пт 8:00–16:30 · сб до 14:30', phone='+7 928 821-72-11')
    sections.filter(page__slug='home', key='faq', lead=OLD_FAQ).update(lead=NEW_FAQ)


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0019_update_concrete_annual_output'),
        ('content', '0003_update_concrete_pump_answer'),
    ]
    operations = [
        migrations.AddField(
            model_name='sitesettings',
            name='phone_dispatch',
            field=models.CharField(blank=True, default=DISPATCH_PHONES,
                                   max_length=50, verbose_name='Диспетчер по бетону'),
        ),
        migrations.AlterField(
            model_name='sitesettings',
            name='phone_extra',
            field=models.CharField(blank=True, default='+7 928 821-72-02',
                                   max_length=40, verbose_name='Дополнительный телефон отдела продаж'),
        ),
        migrations.AlterField(
            model_name='sitesettings',
            name='phone_note',
            field=models.CharField(blank=True,
                                   default='Отдел продаж · пн–пт 8:00–17:00, сб 8:00–15:00',
                                   max_length=100, verbose_name='Подпись под телефоном'),
        ),
        migrations.AlterField(
            model_name='sitesettings',
            name='work_hours',
            field=models.CharField(default=SALES_HOURS, max_length=120,
                                   verbose_name='Режим работы'),
        ),
        migrations.RunPython(update_contact_details, migrations.RunPython.noop),
    ]

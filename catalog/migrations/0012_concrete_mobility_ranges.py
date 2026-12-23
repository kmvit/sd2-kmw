from django.db import migrations


def update_mobility(apps, schema_editor):
    db = schema_editor.connection.alias
    grades = apps.get_model('catalog', 'ConcreteGrade').objects.using(db)
    grades.filter(title__in=['М100', 'М150', 'М200', 'М250', 'М300']).update(mobility='П-2–П-4')
    grades.filter(title__in=['М350', 'М400', 'М450', 'М500', 'М600', 'М800']).update(mobility='П-2–П-5')
    grades.filter(title='М1000').update(mobility='П5 (более 20 см) или самоуплотняющийся SF-2')

    sections = apps.get_model('core', 'Section').objects.using(db)
    old = 'Для М100–М800 доступны П2 или П3, для М1000'
    new = 'Для М100–М300 доступна подвижность П-2–П-4, для М350–М800 — П-2–П-5, для М1000'
    for section in sections.filter(page__slug='beton', key='grades', lead__contains=old):
        section.lead = section.lead.replace(old, new)
        section.save(update_fields=['lead'])


class Migration(migrations.Migration):
    dependencies = [
        ('catalog', '0011_retire_large_well_slabs'),
        ('core', '0021_mineral_powder_page'),
    ]
    operations = [migrations.RunPython(update_mobility)]

from django.db import migrations


def retire_large_well_slabs(apps, schema_editor):
    db = schema_editor.connection.alias
    groups = apps.get_model('catalog', 'ZhbiGroup').objects.using(db)
    items = apps.get_model('catalog', 'ZhbiItem').objects.using(db)
    for slug, title, old_count, new_count in [
        ('plity-perekrytiya-kolodca', '2ПП 20-1 кругл. форма', '6 видов', '5 видов'),
        ('plity-dnishcha-kolodca', 'ПН-20', '3 вида', '2 вида'),
    ]:
        items.filter(group__slug=slug, title=title).update(published=False)
        group = groups.filter(slug=slug).first()
        if group is None:
            continue
        fields = {}
        for name in ('kinds_label', 'summary', 'seo_description'):
            value = getattr(group, name)
            if old_count in value:
                fields[name] = value.replace(old_count, new_count)
        if fields:
            groups.filter(pk=group.pk).update(**fields)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0010_quarry_prices')]
    operations = [migrations.RunPython(retire_large_well_slabs, migrations.RunPython.noop)]

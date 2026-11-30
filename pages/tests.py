from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from core.models import Card, Page


class AnnualOutputTests(TestCase):
    def test_home_and_objects_show_updated_output(self):
        home = Page.objects.create(slug='home', admin_title='Главная')
        objects = Page.objects.create(slug='obekty', admin_title='Объекты')
        home_card = Card.objects.create(
            page=home, section='hero', title='Выпуск бетона и раствора',
            value='150 000 м³ / год',
        )
        objects_card = Card.objects.create(
            page=objects, section='bar', title='Выпуск', value='150 000 м³ в год',
        )
        migration = import_module('core.migrations.0019_update_concrete_annual_output')
        migration.update_output(apps, SimpleNamespace(connection=connection))
        home_card.refresh_from_db()
        objects_card.refresh_from_db()
        self.assertEqual(home_card.value, '250 000 м³ / год')
        self.assertEqual(objects_card.value, '250 000 м³ в год')
        self.assertContains(self.client.get(reverse('home')), '250 000 м³ / год')
        self.assertContains(self.client.get(reverse('obekty')), '250 000 м³ в год')

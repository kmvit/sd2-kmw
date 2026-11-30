from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from content.models import WorkSchedule
from core.models import Card, Page, Section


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


class RequestFormUnitTests(TestCase):
    def test_asphalt_form_starts_in_tonnes_and_concrete_in_cubic_metres(self):
        Page.objects.create(slug='asfalt', admin_title='Асфальт')
        Page.objects.create(slug='beton', admin_title='Бетон')
        asphalt = self.client.get(reverse('asfalt'))
        concrete = self.client.get(reverse('beton'))

        self.assertContains(asphalt, 'id="r-vol-label">Количество (т) и адрес')
        self.assertContains(asphalt, 'placeholder="20 т, Пятигорск"')
        self.assertContains(concrete, 'id="r-vol-label">Объём (м³) и адрес')
        self.assertContains(concrete, 'placeholder="20 м³, Пятигорск"')
        self.assertContains(asphalt, "product.addEventListener('change', syncQuantityUnit)")

    def test_schedule_phone_calls_its_own_number(self):
        page = Page.objects.create(slug='kontakty', admin_title='Контакты')
        Section.objects.create(page=page, key='hours', title='Часы работы')
        WorkSchedule.objects.create(
            title='Отгрузка изделий', weekdays='9:00 — 16:00',
            phone='+7 928 821-72-02')
        response = self.client.get(reverse('kontakty'))
        self.assertContains(
            response, '<a href="tel:+79288217202">+7 928 821-72-02</a>')

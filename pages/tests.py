from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from content.models import WorkSchedule
from core.models import Card, Page, Section, SiteSettings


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


class ContactScheduleTests(TestCase):
    def test_confirmed_schedule_and_department_phones(self):
        migration = import_module('core.migrations.0020_sales_dispatch_schedule')
        site = SiteSettings.get()
        site.work_hours = 'пн–сб, 8:00–16:30'
        site.phone_note = 'Отдел продаж · пн–сб'
        site.save()
        home = Page.objects.create(slug='home', admin_title='Главная')
        contacts = Page.objects.create(slug='kontakty', admin_title='Контакты')
        faq = Section.objects.create(page=home, key='faq', lead=migration.OLD_FAQ)
        Section.objects.create(page=contacts, key='map', title='Контакты')
        Section.objects.create(page=contacts, key='hours', title='Когда что работает')
        sales = WorkSchedule.objects.create(
            title='Отдел продаж', weekdays='8:00 — 16:30',
            phone='+7 928 821-72-11')
        production = WorkSchedule.objects.create(
            title='Производство', weekdays='с 8:00, по графику смен',
            phone='+7 928 821-72-02')
        shipping = WorkSchedule.objects.create(
            title='Отгрузка изделий', weekdays='9:00 — 16:00',
            phone='+7 928 821-72-02')
        quarry = WorkSchedule.objects.create(
            title='Карьер', weekdays='пн–пт 6:00 — 17:00',
            phone='+7 928 340-81-67')

        migration.update_contact_details(apps, SimpleNamespace(connection=connection))
        for obj in (site, faq, sales, production, shipping, quarry):
            obj.refresh_from_db()
        self.assertEqual(site.work_hours, migration.SALES_HOURS)
        self.assertEqual(site.phone_dispatch_list, [
            ('+7 928 821-72-13', '+79288217213'),
            ('+7 928 266-96-03', '+79282669603'),
        ])
        self.assertEqual(faq.lead, migration.NEW_FAQ)
        self.assertEqual(sales.phone_list, [
            ('+7 928 821-72-11', '+79288217211'),
            ('+7 928 821-72-02', '+79288217202'),
        ])
        self.assertEqual(production.phone, '+7 928 821-72-11')
        self.assertEqual(shipping.weekdays, 'пн–пт 8:00–16:30 · сб до 14:30')
        self.assertEqual(shipping.phone, '+7 928 821-72-11')
        self.assertEqual(quarry.phone, '+7 928 340-81-67')
        page = self.client.get(reverse('kontakty'))
        self.assertContains(page, 'Диспетчер по бетону')
        self.assertContains(page, 'href="tel:+79288217213"')
        self.assertContains(page, 'href="tel:+79282669603"')
        self.assertContains(page, 'class="site-tel-stack"')
        self.assertContains(page, 'пн–пт 8:00–17:00 · сб 8:00–15:00')

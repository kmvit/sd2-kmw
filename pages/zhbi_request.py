from decimal import Decimal

from django import forms

from catalog.models import PavingModel, WallBlock
from leads.forms import LeadForm


class ZhbiRequestForm(LeadForm):
    variant = forms.ChoiceField(required=False, label='Изделие / типоразмер')
    quantity = forms.DecimalField(min_value=Decimal('0.01'), max_digits=10, decimal_places=2)
    category = 'ЖБИ, плитка, бордюр'

    def __init__(self, group, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.group = group
        self.fields['variant'].choices = [('', 'Уточнить при расчёте'), *self.variant_choices()]
        self.fields['variant'].widget.attrs.update({'class': 'f-input', 'id': 'r-variant'})
        if group.order_unit == 'шт.':
            self.fields['quantity'] = forms.IntegerField(min_value=1, max_value=9999999999)
        self.fields['quantity'].label = f'Количество, {group.order_unit}'
        self.fields['quantity'].widget.attrs.update({'class': 'f-input', 'id': 'r-quantity'})

    def variant_choices(self):
        if self.group.custom_template == 'zhbi_plitka':
            return self.paving_choices()
        if self.group.custom_template == 'zhbi_bloki':
            items = WallBlock.objects.filter(published=True)
        else:
            items = self.group.items.filter(published=True)
        return [(str(item.pk), item.title) for item in items]

    @staticmethod
    def paving_choices():
        square_titles = ('Квадрат 100 × 100', 'Квадрат 200 × 200')
        models = list(PavingModel.objects.filter(published=True))
        choices = []
        squares = {}
        insertion_index = None
        for item in models:
            if item.title in square_titles and item.thickness in ('60 мм', '40 мм'):
                if insertion_index is None:
                    insertion_index = len(choices)
                squares[(item.title, item.thickness)] = str(item.pk)
            else:
                label = ' · '.join(filter(None, (item.title, item.size, item.thickness)))
                choices.append((str(item.pk), label))
        if insertion_index is None:
            return choices

        square_choices = []
        for thickness in ('60 мм', '40 мм'):
            for title in square_titles:
                value = squares.get((title, thickness))
                if value is None and thickness == '40 мм' and (title, '60 мм') in squares:
                    # Отдельный типоразмер для заявки, без дополнительной строки в прайсе.
                    value = f"{squares[(title, '60 мм')]}-40mm"
                if value is not None:
                    square_choices.append((value, f'{title} × {thickness}'))
        choices[insertion_index:insertion_index] = square_choices
        return choices

    def save(self, commit=True):
        lead = super().save(commit=False)
        selected = self.cleaned_data['variant']
        quantity = format(Decimal(self.cleaned_data['quantity']).normalize(), 'f').replace('.', ',')
        details = [f'Изделие: {self.group.title}', f'Количество: {quantity} {self.group.order_unit}']
        if selected:
            details.append(f'Типоразмер: {dict(self.fields["variant"].choices)[selected]}')
        if lead.details:
            details.append(lead.details)
        lead.product = self.category
        lead.details = '\n'.join(details)
        lead.page = self.group.get_absolute_url()
        if commit:
            lead.save()
        return lead

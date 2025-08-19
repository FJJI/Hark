from django import forms
from .models import Item, StockTransaction, Sale
from dal import autocomplete
from decimal import Decimal, ROUND_HALF_UP
from django.core.exceptions import ValidationError

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['name', 'cost_price', 'recommended_price', 'sale_price']

class StockTransactionForm(forms.ModelForm):
    #  Price Handler
    # Optional helper inputs not stored on model
    target_sale_price = forms.DecimalField(
        max_digits=12, decimal_places=2, required=False,
        help_text="If provided, ROI will be recalculated from this price."
    )
    total_associated_costs = forms.DecimalField(
        max_digits=12, decimal_places=2, required=False, initial=Decimal('0.00'),
        help_text="Sum of extra costs for this batch (freight, taxes, etc.)."
    )
    class Meta:
        model = StockTransaction
        fields = ['item', 'bought_price', 'expected_revenue', 'quantity_added']
        widgets = {
            'item': autocomplete.ModelSelect2(url='item-autocomplete')
        }
def clean(self):
    cleaned = super().clean()

    bought_price = cleaned.get('bought_price')
    qty = cleaned.get('quantity_added')
    roi = cleaned.get('expected_revenue')
    target_price = cleaned.get('target_sale_price')
    total_costs = cleaned.get('total_associated_costs')

    # Basic validation
    if not bought_price:
        raise ValidationError("Bought price is required.")
    if not qty or qty <= 0:
        raise ValidationError("Quantity added must be > 0.")

    # Normalize totals
    total_costs = Decimal(total_costs or 0)

    # Mutual exclusivity: prefer target_price; clear ROI if both present
    if roi not in (None, '') and target_price not in (None, ''):
        roi = None
        cleaned['expected_revenue'] = None

    if (roi in (None, '')) and (target_price in (None, '')):
        raise ValidationError("Provide either Expected ROI (%) or Target Sale Price.")

    # Per‑unit extra, unit cost
    unit_extra = (total_costs / Decimal(qty)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    unit_cost = (Decimal(bought_price) + unit_extra).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    cleaned['unit_extra'] = unit_extra
    cleaned['unit_cost'] = unit_cost

    # Bind ROI ↔ target price
    if target_price not in (None, ''):
        target_price = Decimal(target_price)
        roi_calc = ((target_price / unit_cost) - Decimal('1')) * Decimal('100')
        cleaned['expected_revenue'] = roi_calc.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        cleaned.pop('computed_target_sale_price', None)
    else:
        roi = Decimal(roi)
        price_calc = unit_cost * (Decimal('1') + roi / Decimal('100'))
        cleaned['computed_target_sale_price'] = price_calc.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    return cleaned

class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['item', 'quantity', 'sale_price', 'guia_despacho_id']

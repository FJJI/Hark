from django.shortcuts import render, redirect
from .forms import ItemForm, StockTransactionForm, SaleForm
from django.contrib.auth.decorators import login_required
from dal import autocomplete
from .models import Item
from .forms import StockTransactionForm
from django.db.models import Q
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation


@login_required
def create_item(request):
    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('create_item')
    else:
        form = ItemForm()
    return render(request, 'inventory/create_item.html', {'form': form})

@login_required
def stock_item(request):
    if request.method == 'POST':
        form = StockTransactionForm(request.POST)
        if form.is_valid():
            st = form.save(commit=False)
            item: Item = st.item

            # Extract computed per-unit cost from form.clean()
            unit_cost = form.cleaned_data['unit_cost']            # bought_price + allocated extras
            qty_new = st.quantity_added

            # Weighted-average cost recompute
            qty_old = item.quantity or 0
            cost_old = item.cost_price or Decimal('0.00')

            total_cost_old = (Decimal(qty_old) * Decimal(cost_old))
            total_cost_new = (Decimal(qty_new) * Decimal(unit_cost))
            qty_total = qty_old + qty_new

            if qty_total > 0:
                avg_cost = ((total_cost_old + total_cost_new) / Decimal(qty_total)).quantize(
                    Decimal('0.01'), rounding=ROUND_HALF_UP
                )
            else:
                avg_cost = unit_cost

            # Determine recommended price:
            # - If form computed a target price from ROI, use it.
            # - If user supplied a target price, form.clean() has already normalized ROI or price.
            if 'computed_target_sale_price' in form.cleaned_data:
                recommended = form.cleaned_data['computed_target_sale_price']
            else:
                roi_in = Decimal(form.cleaned_data['expected_revenue'])
                recommended = (avg_cost * (Decimal('1') + roi_in / Decimal('100'))).quantize(
                    Decimal('0.01'), rounding=ROUND_HALF_UP
                )

            # Force-consistency: recompute ROI from the final avg_cost and recommended price
            try:
                if avg_cost > 0:
                    roi_applied = ((recommended / avg_cost) - Decimal('1')) * Decimal('100')
                    roi_applied = roi_applied.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                else:
                    roi_applied = Decimal('0.00')
            except (InvalidOperation, ZeroDivisionError):
                roi_applied = Decimal('0.00')

            # Persist item and transaction
            item.quantity = qty_total
            item.cost_price = avg_cost
            item.recommended_price = recommended
            item.save()

            st.expected_revenue = roi_applied  # overwrite with applied ROI to match monitor
            st.save()

            return redirect('stock_item')
    else:
        form = StockTransactionForm()

    return render(request, 'inventory/stock_item.html', {'form': form})

@login_required
def do_sale(request):
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save(commit=False)
            sale.user = request.user
            sale.save()
            return redirect('do_sale')
    else:
        form = SaleForm()
    return render(request, 'inventory/do_sale.html', {'form': form})

class ItemAutocomplete(autocomplete.Select2QuerySetView):
    def get_queryset(self):
        qs = Item.objects.all().order_by('id')
        if self.q:
            qs = qs.filter(Q(sku__icontains=self.q) | Q(name__icontains=self.q))
        return qs
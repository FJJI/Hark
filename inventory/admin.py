from django.contrib import admin
from .models import Item, StockTransaction, AssociatedCost, Sale

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'quantity', 'cost_price', 'recommended_price', 'sale_price', 'created_at', 'updated_at')
    search_fields = ('sku', 'name')
    list_filter = ('created_at', 'updated_at')
    # in ItemAdmin
    def roi_from_recommended(self, obj):
        try:
            if obj.cost_price and obj.cost_price > 0:
                return round((obj.recommended_price / obj.cost_price - 1) * 100, 2)
        except Exception:
            return None
    roi_from_recommended.short_description = "ROI (%)"
    # add 'roi_from_recommended' to list_display if desired

@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ('item', 'bought_price', 'expected_revenue', 'quantity_added', 'date')
    search_fields = ('item__sku',)
    list_filter = ('date',)

@admin.register(AssociatedCost)
class AssociatedCostAdmin(admin.ModelAdmin):
    list_display = ('stock_transaction', 'description', 'value')

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('item', 'user', 'guia_despacho_id', 'quantity', 'sale_price', 'date')
    search_fields = ('item__sku', 'user__username', 'guia_despacho_id')
    list_filter = ('date',)
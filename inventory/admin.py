from django.contrib import admin
from .models import Inventory, StockTransaction, AssociatedCost, Sale

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'quantity', 'cost_price', 'recommended_price', 'sale_price', 'roi_expected', 'roi_observed', 'created_at', 'updated_at')
    search_fields = ('sku', 'name')
    list_filter = ('created_at', 'updated_at')

@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ('inventory', 'bought_price', 'expected_revenue', 'quantity_added', 'date')
    search_fields = ('inventory__sku',)
    list_filter = ('date',)

@admin.register(AssociatedCost)
class AssociatedCostAdmin(admin.ModelAdmin):
    list_display = ('stock_transaction', 'description', 'value')

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('inventory', 'user', 'guia_despacho_id', 'quantity', 'sale_price', 'date')
    search_fields = ('inventory__sku', 'user__username', 'guia_despacho_id')
    list_filter = ('date',)
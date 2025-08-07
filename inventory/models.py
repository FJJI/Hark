from django.db import models
from django.contrib.auth.models import User
import uuid
import random
import string

def generate_sku():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

class Inventory(models.Model):
    sku = models.CharField(max_length=6, unique=True, default=generate_sku)
    name = models.CharField(max_length=128)
    quantity = models.PositiveIntegerField(default=0)
    cost_price = models.DecimalField(max_digits=12, decimal_places=2)
    recommended_price = models.DecimalField(max_digits=12, decimal_places=2)
    sale_price = models.DecimalField(max_digits=12, decimal_places=2)
    roi_expected = models.DecimalField(max_digits=5, decimal_places=2)
    roi_observed = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class AssociatedCost(models.Model):
    stock_transaction = models.ForeignKey('StockTransaction', on_delete=models.CASCADE, related_name='costs')
    description = models.CharField(max_length=128)
    value = models.DecimalField(max_digits=12, decimal_places=2)

class StockTransaction(models.Model):
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE)
    bought_price = models.DecimalField(max_digits=12, decimal_places=2)
    expected_revenue = models.DecimalField(max_digits=5, decimal_places=2)
    quantity_added = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)

class Sale(models.Model):
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    guia_despacho = models.CharField(max_length=32, blank=True, null=True)
    guia_despacho_id = models.PositiveIntegerField(null=False, unique=True)
    quantity = models.PositiveIntegerField()
    sale_price = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateTimeField(auto_now_add=True)

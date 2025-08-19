from django.urls import path
from . import views
from .views import ItemAutocomplete

urlpatterns = [
    path('create-item/', views.create_item, name='create_item'),
    path('stock-item/', views.stock_item, name='stock_item'),
    path('do-sale/', views.do_sale, name='do_sale'),
    path('item-autocomplete/', ItemAutocomplete.as_view(), name='item-autocomplete'),
]

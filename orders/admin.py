from django.contrib import admin
from .models import SellerOrder

@admin.register(SellerOrder)
class SellerOrderAdmin(admin.ModelAdmin):
    list_display = ("order_id", "seller", "sku", "product_title", "qty", "price", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("order_id", "sku", "seller__business_name")

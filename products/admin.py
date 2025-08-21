from django.contrib import admin
from django.core.mail import send_mail
from .models import SellerProduct

@admin.register(SellerProduct)
class SellerProductAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "seller", "sku", "price", "stock", "payment_mode", "shipping_by", "status", "live_on_main", "created_at")
    list_filter = ("status", "live_on_main", "payment_mode", "shipping_by", "created_at")
    search_fields = ("title", "sku", "seller__user__username", "seller__business_name")

    def save_model(self, request, obj, form, change):
        old_status = None
        if change:
            old = SellerProduct.objects.get(pk=obj.pk)
            old_status = old.status
        super().save_model(request, obj, form, change)

        if change and old_status != obj.status and obj.status == 'approved':
            try:
                send_mail(
                    "Product Approved",
                    f"Hi {obj.seller.user.username}, your product '{obj.title}' (SKU {obj.sku}) is approved.",
                    None, [obj.seller.user.email]
                )
            except Exception:
                pass

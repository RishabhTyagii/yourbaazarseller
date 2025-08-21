from django.contrib import admin
from django.core.mail import send_mail
from .models import Seller

@admin.register(Seller)
class SellerAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "business_name", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "business_name", "gst_number", "pan_number")

    def save_model(self, request, obj, form, change):
        old_status = None
        if change:
            old = Seller.objects.get(pk=obj.pk)
            old_status = old.status
        super().save_model(request, obj, form, change)

        # registration mail (only once when created)
        if not change:
            try:
                send_mail(
                    "Welcome to YourBaazar Seller",
                    f"Hi {obj.user.username}, your seller account has been created. Please upload documents for approval.",
                    None, [obj.user.email]
                )
            except Exception:
                pass

        # approval mail
        if change and old_status != obj.status and obj.status == 'approved':
            try:
                send_mail(
                    "Seller Account Approved",
                    f"Hi {obj.user.username}, your seller account has been approved.",
                    None, [obj.user.email]
                )
            except Exception:
                pass

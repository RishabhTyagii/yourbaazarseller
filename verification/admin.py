from django.contrib import admin
from django.core.mail import send_mail
from .models import SellerDocument

@admin.register(SellerDocument)
class SellerDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "seller", "doc_type", "status", "uploaded_at")
    list_filter = ("doc_type", "status", "uploaded_at")
    search_fields = ("seller__user__username", "seller__business_name")

    def save_model(self, request, obj, form, change):
        old_status = None
        if change:
            old = SellerDocument.objects.get(pk=obj.pk)
            old_status = old.status
        super().save_model(request, obj, form, change)

        if change and old_status != obj.status and obj.status == 'approved':
            try:
                send_mail(
                    "Document Approved",
                    f"Hi {obj.seller.user.username}, your {obj.get_doc_type_display()} document is approved.",
                    None, [obj.seller.user.email]
                )
            except Exception:
                pass

from django import forms
from .models import SellerOrder

class SellerOrderForm(forms.ModelForm):
    class Meta:
        model = SellerOrder
        fields = ['sku', 'qty', 'order_id', 'status', 'payment_method',"customer_name", "customer_email", "customer_phone", "customer_address",] 

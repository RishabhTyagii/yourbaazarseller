from django.contrib import admin

# Register your models here.
# from django import forms
# from .models import SellerWallet
# from accounts.models import Seller

# class WalletUpdateForm(forms.Form):
#     seller = forms.ModelChoiceField(queryset=Seller.objects.all())
#     amount = forms.DecimalField(max_digits=12, decimal_places=2)
#     payment_type = forms.ChoiceField(choices=[('cod','COD'),('online','Online'),('total','Total')])
from .models import SellerWallet, WalletTransaction

admin.site.register(SellerWallet)
admin.site.site_header = "Your Bazaar Seller Admin"
admin.site.register(WalletTransaction)

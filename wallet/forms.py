from django import forms
from accounts.models import Seller
from .models import WalletTransaction

class WalletUpdateForm(forms.Form):
    seller = forms.ModelChoiceField(queryset=Seller.objects.all())
    amount = forms.DecimalField(max_digits=10, decimal_places=2)
    payment_type = forms.ChoiceField(
        choices=[('cod', 'COD'), ('online', 'Online'), ('total', 'Total')]
    )
    transaction_type = forms.ChoiceField(
        choices=[('add', 'Add'), ('deduct', 'Deduct')]
    )
    remark = forms.CharField(widget=forms.Textarea, required=False)

    # ✅ New fields
    bank_account_or_upi = forms.CharField(required=False, label="Bank Account / UPI")
    transaction_number = forms.CharField(required=False, label="Transaction Number")

    def save(self):
        """Update seller wallet and save transaction"""
        seller = self.cleaned_data['seller']
        amount = self.cleaned_data['amount']
        payment_type = self.cleaned_data['payment_type']
        transaction_type = self.cleaned_data['transaction_type']
        remark = self.cleaned_data.get('remark', '')
        bank_account_or_upi = self.cleaned_data.get('bank_account_or_upi', '')
        transaction_number = self.cleaned_data.get('transaction_number', '')

        # Update wallet balances
        if transaction_type == 'add':
            if payment_type == 'cod':
                seller.wallet_cod_balance += amount
            elif payment_type == 'online':
                seller.wallet_online_balance += amount
            elif payment_type == 'total':
                seller.wallet_balance += amount
        else:  # deduct
            if payment_type == 'cod':
                seller.wallet_cod_balance = max(seller.wallet_cod_balance - amount, 0)
            elif payment_type == 'online':
                seller.wallet_online_balance = max(seller.wallet_online_balance - amount, 0)
            elif payment_type == 'total':
                seller.wallet_balance = max(seller.wallet_balance - amount, 0)

        # Always keep total balance in sync
        seller.wallet_balance = seller.wallet_cod_balance + seller.wallet_online_balance
        seller.save()

        # Save transaction
        WalletTransaction.objects.create(
            seller=seller,
            amount=amount,
            payment_type=payment_type,
            transaction_type=transaction_type,
            remark=remark,
            bank_account_or_upi=bank_account_or_upi,
            transaction_number=transaction_number
        )

        return seller

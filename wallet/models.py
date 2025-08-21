# wallet/models.py
from django.db import models
from django.conf import settings
from decimal import Decimal

class SellerWallet(models.Model):
    seller = models.OneToOneField('accounts.Seller', on_delete=models.CASCADE, related_name='wallet')
    total_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cod_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    online_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Wallet of {self.seller.user.username}"


class WalletTransaction(models.Model):
    wallet = models.ForeignKey(SellerWallet, on_delete=models.CASCADE, related_name="transactions")
    transaction_type = models.CharField(max_length=20, choices=[('add','Add'),('deduct','Deduct')])
    payment_type = models.CharField(max_length=20, choices=[('cod','COD'),('online','Online'),('total','Total')])
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    remark = models.TextField(blank=True, null=True)
        # New fields
    bank_account_or_upi = models.CharField(max_length=100, blank=True, null=True)
    transaction_number = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.wallet.seller.user.username} - {self.transaction_type} {self.amount}"

    def save(self, *args, **kwargs):
        # पहले से कोई पुराना transaction है तो उसे दुबारा balance में add मत करना
        is_new = self._state.adding  

        super().save(*args, **kwargs)

        if is_new:  
            # wallet balances update करो
            wallet = self.wallet
            amt = Decimal(self.amount)

            if self.transaction_type == "add":
                wallet.total_balance += amt
                if self.payment_type == "cod":
                    wallet.cod_balance += amt
                elif self.payment_type == "online":
                    wallet.online_balance += amt

            elif self.transaction_type == "deduct":
                wallet.total_balance -= amt
                if self.payment_type == "cod":
                    wallet.cod_balance -= amt
                elif self.payment_type == "online":
                    wallet.online_balance -= amt

            wallet.save()

# # wallet/signals.py
# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from orders.models import Order  # aapka order model
# from .models import SellerWallet

# @receiver(post_save, sender=Order)
# def update_seller_wallet(sender, instance, created, **kwargs):
#     if created:
#         wallet, _ = SellerWallet.objects.get_or_create(seller=instance.seller)
#         amount = instance.qty * instance.price

#         if instance.payment_method == 'cod':
#             wallet.cod_balance += amount
#         else:
#             wallet.online_balance += amount

#         wallet.total_balance = wallet.cod_balance + wallet.online_balance
#         wallet.save()

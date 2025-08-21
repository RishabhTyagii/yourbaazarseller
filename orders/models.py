from django.db import models

class SellerOrder(models.Model):
    STATUS = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_CHOICES = [
        ('online', 'Paid Online'),
        ('cod', 'Paid COD'),
    ]

    seller = models.ForeignKey('accounts.Seller', on_delete=models.CASCADE, related_name='orders')
    sku = models.CharField(max_length=64)
    product_title = models.CharField(max_length=255)
    qty = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    order_id = models.CharField(max_length=64)  # from main YourBaazar site
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    payment_method = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='cod')  # ✅ नया field
    created_at = models.DateTimeField(auto_now_add=True)
    customer_name = models.CharField(max_length=255, blank=True, null=True)
    customer_email = models.EmailField(max_length=255, blank=True, null=True)
    customer_phone = models.CharField(max_length=20, blank=True, null=True)
    customer_address = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.order_id} - {self.sku}"
    
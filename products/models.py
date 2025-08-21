from django.db import models

class SellerProduct(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    PAYMENT_CHOICES = [
        ('cod', 'Cash on Delivery'),
        ('online', 'Online Payment'),
        ('both', 'Both Available'),
    ]

    SHIPPING_CHOICES = [
        ('seller', 'Shipping by Seller'),
        ('yourbaazar', 'Shipping by YourBaazar'),
    ]

    seller = models.ForeignKey('accounts.Seller', on_delete=models.CASCADE, related_name='products')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    sku = models.CharField(max_length=64, unique=True)
    
    # Images
    main_image = models.ImageField(upload_to='product_images/%Y/%m/', blank=True, null=True)
    image1 = models.ImageField(upload_to='product_images/%Y/%m/', blank=True, null=True)
    image2 = models.ImageField(upload_to='product_images/%Y/%m/', blank=True, null=True)
    image3 = models.ImageField(upload_to='product_images/%Y/%m/', blank=True, null=True)
    image4 = models.ImageField(upload_to='product_images/%Y/%m/', blank=True, null=True)
    image5 = models.ImageField(upload_to='product_images/%Y/%m/', blank=True, null=True)
    image6 = models.ImageField(upload_to='product_images/%Y/%m/', blank=True, null=True)

    # Shipping & payment
    payment_mode = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='both')
    shipping_by = models.CharField(max_length=15, choices=SHIPPING_CHOICES, default='yourbaazar')
    
    # Dimensions & shipping
    length = models.DecimalField(max_digits=8, decimal_places=2, default=0.0, help_text="Length in cm")
    width = models.DecimalField(max_digits=8, decimal_places=2, default=0.0, help_text="Width in cm")
    height = models.DecimalField(max_digits=8, decimal_places=2, default=0.0, help_text="Height in cm")
    weight = models.DecimalField(max_digits=8, decimal_places=2, default=0.0, help_text="Weight in kg")
    minimum_shipping = models.DecimalField(max_digits=10, decimal_places=2, default=0.0, help_text="Minimum shipping cost")

    # Size & extended color
    size = models.CharField(max_length=50, blank=True, null=True, help_text="Product size")
    size_price_explanation = models.TextField(blank=True, null=True, help_text="Explain any extra price for this size")
    is_it_extended_color_of_already_listed_product = models.BooleanField(
        default=False,
        help_text="Is this an extended color of an already listed product?"
    )
    already_listed_product = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='extended_colors',
        help_text="If extended color, select the original product"
    )

    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    live_on_main = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('seller', 'sku'),)

    def __str__(self):
        return f"{self.title} ({self.sku})"
    def save(self, *args, **kwargs):
        # Prepend seller ID to SKU before saving
        if self.seller and self.sku:
            # Check if seller ID is already prepended to avoid duplication
            if not str(self.sku).startswith(f"{self.seller.id}-"):
                self.sku = f"{self.seller.id}-{self.sku}"
        super().save(*args, **kwargs)
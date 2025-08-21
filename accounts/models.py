from django.db import models
from django.contrib.auth.models import User

class Seller(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='seller')
    business_name = models.CharField(max_length=200)
    gst_number = models.CharField(max_length=30, blank=True,null=True)
    pan_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True) 
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.business_name} ({self.user.username})"

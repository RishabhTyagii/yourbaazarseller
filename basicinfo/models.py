from django.db import models
from ckeditor.fields import RichTextField
from django.conf import settings
from accounts.models import Seller
# Create your models here.

        

class contact_us(models.Model):
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name="contacts", blank=True, null=True)  # ✅ seller se link
    name = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    subject = models.CharField(max_length=255, blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"
    
# class contact_us(models.Model):
#     user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
#     name=models.CharField(max_length=255, blank=True, null=True)
#     email=models.EmailField(max_length=255, blank=True, null=True)
#     phone=models.CharField(max_length=20, blank=True, null=True)
#     subject=models.CharField(max_length=255, blank=True, null=True)
#     created_at = models.DateTimeField(auto_now_add=True,blank=True, null=True)
#     message=models.TextField(blank=True, null=True)
#     is_resolved = models.BooleanField(default=False)  # ✅ Add this
#     def __str__(self):
#         return f"{self.name} - {self.subject}"
    

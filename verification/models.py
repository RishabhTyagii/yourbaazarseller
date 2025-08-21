from django.db import models

class SellerDocument(models.Model):
    class DocType(models.TextChoices):
        PAN = 'pan', 'PAN'
        PASSPORT = 'passport', 'Passport'
        DRIVING_LICENSE = 'driving_license', 'Driving License'
        UPI = 'upi', 'UPI ID Proof'
        AADHAAR = 'aadhaar', 'Aadhaar'
        GST = 'gst', 'GST Registration'
        BANK = 'bank', 'Cancelled Cheque / Bank Proof'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        

    seller = models.ForeignKey('accounts.Seller', on_delete=models.CASCADE, related_name='documents')
    doc_type = models.CharField(max_length=20, choices=DocType.choices)
    file = models.FileField(upload_to='seller_docs/%Y/%m/')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.seller} - {self.get_doc_type_display()}"

    def can_reupload(self):
        """Return True only if this document is REJECTED."""
        return self.status == self.Status.REJECTED

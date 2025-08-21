from django import forms
from .models import SellerDocument

class SellerDocumentForm(forms.ModelForm):
    class Meta:
        model = SellerDocument
        fields = ['doc_type', 'file']

    def __init__(self, *args, **kwargs):
        self.seller = kwargs.pop('seller', None)
        super().__init__(*args, **kwargs)

    def clean_doc_type(self):
        doc_type = self.cleaned_data.get('doc_type')
        if self.seller:
            existing = SellerDocument.objects.filter(
                seller=self.seller,
                doc_type=doc_type
            ).exclude(status=SellerDocument.Status.REJECTED)
            if existing.exists():
                raise forms.ValidationError(
                    f"You already have uploaded this document type. Wait for yourbaazar's Team approval or re-upload if rejected."
                )
        return doc_type

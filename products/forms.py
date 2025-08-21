from django import forms
from .models import SellerProduct
class SellerProductForm(forms.ModelForm):
    class Meta:
        model = SellerProduct
        fields = [
            'title', 'description', 'price', 'stock', 'sku',
            'main_image', 'image1', 'image2', 'image3', 'image4', 'image5', 'image6',
            'length', 'width', 'height', 'weight', 'minimum_shipping',
            'size', 'size_price_explanation',
            'is_it_extended_color_of_already_listed_product',
            'already_listed_product',
            'payment_mode', 'shipping_by'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows':3}),
            'size_price_explanation': forms.Textarea(attrs={'rows':2}),
        }

    def __init__(self, *args, **kwargs):
        seller = kwargs.pop('seller', None)
        super().__init__(*args, **kwargs)

        if seller:
            approved_products = SellerProduct.objects.filter(
                seller=seller,
                status=SellerProduct.Status.APPROVED
            )
            self.fields['already_listed_product'].queryset = approved_products

        self.fields['already_listed_product'].widget.attrs['style'] = 'display:none;'
        # Make these fields required in the form (or you can leave as default)
        self.fields['payment_mode'].required = True
        self.fields['shipping_by'].required = True

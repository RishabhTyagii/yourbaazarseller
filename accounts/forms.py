from django import forms
from django.contrib.auth.models import User
from .models import Seller

class SellerRegisterForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Seller
        fields = ["business_name", "gst_number", "pan_number", "address"]

    def clean_username(self):
        u = self.cleaned_data["username"]
        if User.objects.filter(username=u).exists():
            raise forms.ValidationError("Username already taken")
        return u

    def save(self, commit=True):
        data = self.cleaned_data
        user = User(username=data["username"], email=data["email"])
        user.set_password(data["password"])
        if commit:
            user.save()
        seller = Seller(
            user=user,
            business_name=data["business_name"],
            gst_number=data.get("gst_number", ""),
            pan_number=data.get("pan_number", ""),
            address=data.get("address", ""),
        )
        if commit:
            seller.save()
        return seller

# -------------------
# Forget-password forms
# -------------------

class SellerForgetPasswordForm(forms.Form):
    email = forms.EmailField(label="Registered Email")

    def clean_email(self):
        email = self.cleaned_data.get("email")
        users = User.objects.filter(email=email)
        if not users.exists():
            raise forms.ValidationError("Email not registered")
        if users.count() > 1:
            raise forms.ValidationError("Multiple accounts found with this email. Contact admin.")
        return email

class OTPVerifyForm(forms.Form):
    otp = forms.CharField(max_length=6, label="OTP")

    def clean_otp(self):
        otp = self.cleaned_data.get("otp")
        return otp

class ResetPasswordForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput, label="New Password")
    confirm_password = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")

    def clean(self):
        cleaned_data = super().clean()
        pw = cleaned_data.get("password")
        cpw = cleaned_data.get("confirm_password")
        if pw and cpw and pw != cpw:
            raise forms.ValidationError("Passwords do not match")
        return cleaned_data

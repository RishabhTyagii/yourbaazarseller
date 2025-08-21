from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import SellerRegisterForm, SellerForgetPasswordForm, OTPVerifyForm, ResetPasswordForm
from orders.models import SellerOrder
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from django.contrib.auth import logout
from django.utils import timezone
from datetime import timedelta, datetime
from django.contrib.auth.models import User
import random
from .models import Seller

from django.core.mail import send_mail
from django.conf import settings

# ---------------- Registration ----------------
def register(request):
    
    if request.method == 'POST':
        if 'otp_verify' in request.POST:
            input_otp = request.POST.get('otp')
            session_otp = request.session.get('otp')
            otp_time_str = request.session.get('otp_time')
            seller_data = request.session.get('seller_data')
            
            
            if not all([session_otp, otp_time_str, seller_data]):
                messages.error(request, 'Session expired. Please register again.')
                return redirect('accounts:register')

            otp_time = datetime.fromisoformat(otp_time_str)
            if timezone.now() > otp_time + timedelta(minutes=5):
                messages.error(request, 'OTP expired. Please register again.')
                request.session.clear()
                return redirect('accounts:register')

            if input_otp == str(session_otp):
                data = seller_data

                if User.objects.filter(username=data["username"]).exists():
                    messages.error(request, "Username already exists. Please choose a different username.")
                    return redirect('accounts:register')
                
                if User.objects.filter(email=data["email"]).exists():
                    messages.error(request, "Email already registered. Please use a different email.")
                    return redirect('accounts:register')

                if Seller.objects.filter(business_name=data["business_name"]).exists():
                   messages.error(request, "Business name already exists. Please choose a different name.")
                   return redirect('accounts:register')


                user = User(username=data["username"], email=data["email"])
                user.set_password(data["password"])
                user.save()
                seller = Seller(
                    user=user,
                    business_name=data["business_name"],
                    gst_number=data.get("gst_number", ""),
                    pan_number=data.get("pan_number", ""),
                    address=data.get("address", "")
                )
                seller.save()

                request.session.clear()
                messages.success(request, 'Account created. Please wait for admin approval.')
                return redirect('accounts:login')
            else:
                messages.error(request, 'Invalid OTP. Try again.')
                return redirect('accounts:register')

        # First submission of form
        form = SellerRegisterForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            otp = random.randint(100000, 999999)
            request.session['otp'] = otp
            request.session['otp_time'] = timezone.now().isoformat()
            request.session['seller_data'] = data

            # -------- Professional OTP Email --------
            subject = "YourBaazar — Email Verification OTP"
            text_message = f"""Hello {data['username']},

Use the OTP below to verify your YourBaazar Seller account.

OTP: {otp}

This code is valid for 5 minutes. Do not share it with anyone.

If you did not initiate this request, you can safely ignore this email.

— Team YourBaazar
"""

            logo_url = request.build_absolute_uri('https://www.yourbaazar.com/static/icon/website_logo.png')
            brand_color = "#1a73e8"

            html_message = f"""
            <!doctype html>
            <html lang="en">
              <head>
                <meta charset="utf-8">
                <title>YourBaazar OTP</title>
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>
                  .container {{
                    max-width: 560px; margin: 0 auto; background: #ffffff; 
                    border-radius: 12px; overflow: hidden; border: 1px solid #eef1f5;
                    font-family: -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Inter,Helvetica,Arial,sans-serif;
                  }}
                  .header {{
                    background: {brand_color}; padding: 20px; text-align: center;
                  }}
                  .logo {{
                    width: 56px; height: 56px; display: block; margin: 0 auto 8px auto;
                  }}
                  .brand {{
                    color: #ffffff; font-size: 18px; font-weight: 600; margin: 0;
                  }}
                  .body {{
                    padding: 24px; color: #0f172a;
                  }}
                  .title {{
                    font-size: 20px; margin: 0 0 8px 0; font-weight: 700;
                  }}
                  .subtitle {{
                    color: #475569; margin: 0 0 16px 0; line-height: 1.5;
                  }}
                  .otp {{
                    font-size: 28px; letter-spacing: 6px; text-align: center; 
                    padding: 14px 0; border-radius: 10px; background: #f1f5f9; 
                    border: 1px dashed #cbd5e1; font-weight: 700; color: #0f172a;
                  }}
                  .note {{
                    font-size: 13px; color: #64748b; margin-top: 16px; line-height: 1.6;
                  }}
                  .footer {{
                    text-align: center; font-size: 12px; color: #94a3b8; padding: 20px;
                  }}
                  a {{ color: {brand_color}; text-decoration: none; }}
                </style>
              </head>
              <body style="background:#f6f8fb; padding:20px;">
                <div class="container">
                  <div class="header">
                    <img class="logo" src="{logo_url}" alt="YourBaazar Logo">
                    <p class="brand">YourBaazar Seller</p>
                  </div>
                  <div class="body">
                    <h1 class="title">Verify your email</h1>
                    <p class="subtitle">
                      Hi {data['username']},<br>
                      Use the One-Time Password (OTP) below to complete your YourBaazar Seller registration.
                    </p>
                    <div class="otp">{otp}</div>
                    <p class="note">
                      This OTP is valid for <strong>5 minutes</strong>. Please do not share it with anyone.
                      If you didn't request this, you can safely ignore this email.
                    </p>
                  </div>
                  <div class="footer">
                    © {timezone.now().year} YourBaazar. All rights reserved.
                  </div>
                </div>
              </body>
            </html>
            """

            from_email = getattr(settings, 'EMAIL_HOST_USER', 'noreply@yourbaazar.com')
            send_mail(subject, text_message, from_email, [data['email']], html_message=html_message)

            messages.info(request, f"OTP sent to email. Please enter OTP to complete registration.")
            return render(request, 'accounts/verify_otp.html', {'email': data['email']})
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SellerRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})

# ---------------- Dashboard ----------------
@login_required
def dashboard(request):
    seller = getattr(request.user, 'seller', None)
    total_orders = SellerOrder.objects.filter(seller=seller).count()
    
    amount_expr = ExpressionWrapper(F("qty") * F("price"), output_field=DecimalField(max_digits=12, decimal_places=2))
    delivered_orders = SellerOrder.objects.filter(seller=seller, status='delivered')
    
    agg = delivered_orders.aggregate(total=Sum(amount_expr))
    total_sales = agg["total"] or 0
    
    online_sales = delivered_orders.filter(payment_method='online').aggregate(total=Sum(amount_expr))["total"] or 0
    cod_sales = delivered_orders.filter(payment_method='cod').aggregate(total=Sum(amount_expr))["total"] or 0
    
    return render(request, 'accounts/dashboard.html', {
        'seller': seller,
        'total_orders': total_orders,
        'total_sales': total_sales,
        'online_sales': online_sales,
        'cod_sales': cod_sales
    })

# ---------------- Logout ----------------
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('accounts:login')

# ---------------- Forget Password ----------------
def forget_password(request):
    if request.method == 'POST':
        form = SellerForgetPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            users = User.objects.filter(email=email)
            
            if not users.exists():
                messages.error(request, "Email not registered")
                return redirect('accounts:forget_password')
            elif users.count() > 1:
                messages.error(request, "Multiple accounts found with this email. Contact admin.")
                return redirect('accounts:forget_password')

            # Generate OTP
            otp = random.randint(100000, 999999)
            request.session['fp_otp'] = otp
            request.session['fp_email'] = email
            request.session['fp_time'] = timezone.now().isoformat()

            # Email sending
            subject = 'YourBaazar Password Reset OTP'
            from_email = getattr(settings, 'EMAIL_HOST_USER', 'noreply@yourbaazar.com')
            
            logo_url = request.build_absolute_uri('/static/icons/logo.png')
            
            html_message = f"""
            <div style="font-family: Arial, sans-serif; background:#f7f9fc; padding:20px;">
              <div style="max-width:600px; margin:auto; background:#ffffff; border-radius:8px; overflow:hidden; box-shadow:0 0 10px rgba(0,0,0,0.1);">
                <div style="background:#1a73e8; padding:20px; text-align:center; color:#fff;">
                  <img src="{logo_url}" alt="YourBaazar Logo" style="width:80px; margin-bottom:10px;">
                  <h2 style="margin:0; font-size:24px;">YourBaazar</h2>
                  <p style="margin:5px 0 0; font-size:16px;">Password Reset OTP</p>
                </div>
                <div style="padding:20px; text-align:center;">
                  <h3 style="font-size:20px; color:#333;">OTP Code</h3>
                  <p style="font-size:28px; font-weight:bold; letter-spacing:2px; margin:20px 0; display:inline-block; padding:15px 25px; border:2px dashed #1a73e8; border-radius:8px;">{otp}</p>
                  <p style="color:#555;">This OTP is valid for 5 minutes.<br>Do not share it with anyone.</p>
                </div>
                <div style="background:#f1f3f5; padding:15px; text-align:center; font-size:12px; color:#888;">
                  <p>© {timezone.now().year} YourBaazar. All rights reserved.</p>
                </div>
              </div>
            </div>
            """

            text_message = f"Your OTP for password reset is: {otp}. Valid for 5 minutes."

            send_mail(subject, text_message, from_email, [email], html_message=html_message)

            messages.info(request, "OTP sent to your email (check console).")
            return redirect('accounts:verify_fp_otp')
    else:
        form = SellerForgetPasswordForm()
    return render(request, 'accounts/forget_password.html', {'form': form})


def verify_fp_otp(request):
    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            input_otp = form.cleaned_data['otp']
            session_otp = request.session.get('fp_otp')
            otp_time_str = request.session.get('fp_time')
            email = request.session.get('fp_email')
            
            
            if not all([session_otp, otp_time_str, email]):
                messages.error(request, "Session expired. Try again.")
                return redirect('accounts:forget_password')

            otp_time = datetime.fromisoformat(otp_time_str)
            if timezone.now() > otp_time + timedelta(minutes=5):
                messages.error(request, "OTP expired. Try again.")
                request.session.clear()
                return redirect('accounts:forget_password')

            if str(input_otp) == str(session_otp):
                messages.success(request, "OTP verified. Set new password.")
                return redirect('accounts:reset_password')
            else:
                messages.error(request, "Invalid OTP. Try again.")
                return redirect('accounts:verify_fp_otp')
    else:
        form = OTPVerifyForm()
    return render(request, 'accounts/verify_otp.html', {'form': form})

def reset_password(request):
    email = request.session.get('fp_email')
    if not email:
        messages.error(request, "Session expired. Start again.")
        return redirect('accounts:forget_password')

    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data['password']
            try:
                user = User.objects.get(email=email)
                user.set_password(password)
                user.save()
                request.session.clear()
                messages.success(request, "Password reset successfully.")
                return redirect('accounts:login')
            except User.DoesNotExist:
                messages.error(request, "User not found. Try again.")
                return redirect('accounts:forget_password')
    else:
        form = ResetPasswordForm()
    return render(request, 'accounts/reset_password.html', {'form': form})

from django.contrib.auth import authenticate, login
from django.contrib import messages


from django.shortcuts import render, redirect



def login_view(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username_or_email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome {user.username}!")
            return redirect("accounts:dashboard")
        else:
            messages.error(request, "Invalid username/email or password.")  # ✅ yeh dikhna chahiye
            return redirect("accounts:login")  # render ke bajaye redirect use karo

    return render(request, "accounts/login.html")




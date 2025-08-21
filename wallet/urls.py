from django.urls import path
from . import views

app_name = "wallet"   # 🔑 namespace set karo

urlpatterns = [
    path("", views.wallet_view, name="index"),   # seller wallet page
    path('seller/update/', views.admin_wallet_update, name='admin_wallet_update'),
    path('seller/wallet/history/', views.seller_wallet_history, name='seller_wallet_history'),
]

from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
     path('forget-password/', views.forget_password, name='forget_password'),
    path('verify-otp/', views.verify_fp_otp, name='verify_fp_otp'),
    path('reset-password/', views.reset_password, name='reset_password'),
]

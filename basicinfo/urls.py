
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.shortcuts import get_object_or_404, render
app_name = "basicinfo"
urlpatterns = [
    # path('contact_us/', views.nextpage, name='nextpage'),
    path('contact_us/', views.contactus, name='contactus'),
    path('contact-queries/', views.contact_query_list, name='contact_query_list'),
    path('toggle-query-status/', views.toggle_query_status, name='toggle_query_status'),
    path('profile/', views.view_profile, name='view_profile'), 
    path('about_us/', views.about_us, name='about_us'),
    path('privacy_policy/', views.privacy_policy, name='privacy_policy'),


      
# path('contact_success/', views.contactus, name='contact_success'),  # Added success page URL



    ]
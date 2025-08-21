from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_orders, name='list'),
    path('add/', views.add_order, name='add'),
    path("<int:pk>/", views.order_detail, name="detail"),
      path("<int:pk>/invoice/", views.order_invoice, name="invoice"), 
]

from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.create, name='create'),
    path('', views.list_products, name='list'),
    path('update-stock/<int:product_id>/', views.update_stock, name='update_stock'),
     path("products/", views.admin_product_list, name="admin_product_list"),
  path('products/<int:product_id>/<str:action>/', views.admin_product_update_status, name='admin_product_update_status'),
    path('detail/<int:pk>/', views.product_detail, name='product_detail'),
    path('admin/product/<int:product_id>/live/<str:action>/', 
     views.admin_product_update_live, 
     name='admin_product_update_live'),

]

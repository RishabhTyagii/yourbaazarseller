from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload, name='upload'),
    path('list/', views.list_docs, name='list'),
     path('dashboard/', views.documents_dashboard, name='dashboard'),
]

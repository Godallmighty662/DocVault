from django.urls import path
from vault import views

urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('file/<int:pk>/', views.view_file, name='file'),
    path('logout/', views.sign_out, name='logout'),
    path('delete/<int:pk>/', views.delete, name='delete'),
]

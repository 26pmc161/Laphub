from django.urls import path
from .views import (
    admin_dashboard_view, add_laptop_view, edit_laptop_view, delete_laptop_view, 
    update_stock_view, update_order_status_view
)

app_name = 'admin_portal'

urlpatterns = [
    path('', admin_dashboard_view, name='dashboard'),
    path('laptop/add/', add_laptop_view, name='add_laptop'),
    path('laptop/edit/<int:laptop_id>/', edit_laptop_view, name='edit_laptop'),
    path('laptop/delete/<int:laptop_id>/', delete_laptop_view, name='delete_laptop'),
    path('laptop/stock/<int:laptop_id>/', update_stock_view, name='update_stock'),
    path('order/status/<int:order_id>/', update_order_status_view, name='update_order_status'),
]

from django.urls import path
from .views import checkout_view, order_success_view, invoice_view, api_orders_list_view

app_name = 'orders'

urlpatterns = [
    path('checkout/', checkout_view, name='checkout'),
    path('success/<int:order_id>/', order_success_view, name='success'),
    path('invoice/<int:order_id>/', invoice_view, name='invoice'),
    path('api/orders/', api_orders_list_view, name='api_orders'),
]

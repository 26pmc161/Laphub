from django.urls import path
from .views import cart_detail_view, cart_add_view, cart_update_view, cart_remove_view

app_name = 'cart'

urlpatterns = [
    path('', cart_detail_view, name='detail'),
    path('add/<int:laptop_id>/', cart_add_view, name='add'),
    path('update/<int:laptop_id>/', cart_update_view, name='update'),
    path('remove/<int:laptop_id>/', cart_remove_view, name='remove'),
]

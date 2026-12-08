from django.urls import path
from .views import (
    login_view, register_view, logout_view, 
    dashboard_view, cancel_order_view, update_profile_view
)

app_name = 'accounts'

urlpatterns = [
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('order/cancel/<int:order_id>/', cancel_order_view, name='cancel_order'),
    path('profile/update/', update_profile_view, name='update_profile'),
]

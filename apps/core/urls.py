from django.urls import path
from .views import home_view, newsletter_subscribe

app_name = 'core'

urlpatterns = [
    path('', home_view, name='home'),
    path('newsletter/', newsletter_subscribe, name='newsletter'),
]

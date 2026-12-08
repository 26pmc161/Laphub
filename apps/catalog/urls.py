from django.urls import path
from .views import (
    catalog_list_view, laptop_detail_view, submit_review_view,
    wishlist_view, toggle_wishlist_view, remove_from_wishlist_view,
    api_brands_view, api_categories_view, api_products_view
)

app_name = 'catalog'

urlpatterns = [
    path('', catalog_list_view, name='list'),
    path('wishlist/', wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:laptop_id>/', toggle_wishlist_view, name='toggle_wishlist'),
    path('wishlist/remove/<int:laptop_id>/', remove_from_wishlist_view, name='remove_wishlist'),
    path('api/brands/', api_brands_view, name='api_brands'),
    path('api/categories/', api_categories_view, name='api_categories'),
    path('api/products/', api_products_view, name='api_products'),
    path('<slug:slug>/review/', submit_review_view, name='submit_review'),
    path('<slug:slug>/', laptop_detail_view, name='detail'),
]


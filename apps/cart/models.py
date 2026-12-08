from django.db import models
from django.contrib.auth.models import User
from apps.catalog.models import Laptop

class Cart(models.Model):
    """
    Database entity for user and session shopping carts.
    Referenced by orders.cart_id as a Foreign Key.
    """
    cart_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='db_carts')
    session_key = models.CharField(max_length=40, blank=True, default='')
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cart'
        verbose_name = 'Shopping Cart'
        verbose_name_plural = 'Shopping Carts'

    def __str__(self):
        return f"Cart #{self.cart_id}"


class CartItem(models.Model):
    """
    Persistent line item inside a user's active shopping cart.
    """
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    laptop = models.ForeignKey(Laptop, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    specs = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cart_item'
        unique_together = ('cart', 'laptop')

    def __str__(self):
        return f"{self.quantity}x {self.laptop.title} (Cart #{self.cart_id})"

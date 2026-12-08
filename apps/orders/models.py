from django.db import models
from django.contrib.auth.models import User
from apps.catalog.models import Laptop
from apps.cart.models import Cart
import uuid

class Order(models.Model):
    STATUS_CHOICES = (
        ('Order Placed', 'Order Placed'),
        ('Payment Verified', 'Payment Verified'),
        ('Benchmarking & QA', 'Benchmarking & QA'),
        ('Dispatched (FedEx)', 'Dispatched (FedEx)'),
        ('Out for Delivery', 'Out for Delivery'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )

    order_number = models.CharField(max_length=50, unique=True, default='')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    cart = models.ForeignKey(Cart, on_delete=models.SET_NULL, null=True, blank=True, db_column='cart_id', related_name='orders')
    
    # Contact & Shipping
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=50)
    country = models.CharField(max_length=100, default='United States')
    street_address = models.CharField(max_length=255)
    suite = models.CharField(max_length=100, blank=True, default='')
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=50)
    zip_code = models.CharField(max_length=20)
    
    # Logistics
    delivery_method = models.CharField(max_length=100, default='Standard Insured Freight')
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    tracking_id = models.CharField(max_length=100, default='FX-9920148201')
    serial_number = models.CharField(max_length=100, default='SN: G16-992-KLA8')
    estimated_delivery = models.CharField(max_length=150, default='Tomorrow by 4:30 PM')
    
    # Financials
    payment_method = models.CharField(max_length=50, default='Credit / Debit')
    payment_status = models.CharField(max_length=50, default='Paid')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Dispatched (FedEx)')
    
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"#LH-ORD-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    @property
    def step_index(self):
        steps = {
            'Order Placed': 1,
            'Payment Verified': 2,
            'Benchmarking & QA': 3,
            'Dispatched (FedEx)': 4,
            'Out for Delivery': 5,
            'Delivered': 6,
            'Cancelled': 0
        }
        return steps.get(self.status, 4)

    def __str__(self):
        return f"{self.order_number} - {self.full_name} (${self.total_amount})"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    laptop = models.ForeignKey(Laptop, on_delete=models.PROTECT)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    selected_specs = models.CharField(max_length=255, default='Standard Factory Configuration')

    @property
    def total_cost(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity}x {self.laptop.title} ({self.order.order_number})"

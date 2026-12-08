from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.db import transaction
from apps.cart.cart import Cart
from apps.cart.models import Cart as CartModel
from apps.catalog.models import Laptop
from .models import Order, OrderItem
from decimal import Decimal
import random

def checkout_view(request):
    if not request.user.is_authenticated:
        messages.info(request, "Please sign in to proceed with hardware checkout.")
        return redirect(f"/accounts/login/?next={request.path}")
    cart = Cart(request)
    
    # On GET only: if cart is completely empty, populate with an active in-stock laptop for demo preview
    if request.method == 'GET' and len(cart) == 0:
        featured = Laptop.objects.filter(is_active=True, status='In Stock', stock__gt=0).first()
        if featured:
            cart.add(featured, quantity=1, specs=f"{featured.processor} • {featured.gpu} • {featured.ram}")

    if request.method == 'GET':
        unavailable_items = cart.get_unavailable_items()
        if unavailable_items:
            reasons = "; ".join(item['reason'] for item in unavailable_items)
            messages.error(request, f"Some items in your cart are unavailable for purchase: {reasons}")
            return redirect('cart:detail')
            
    # Default prefill info from User Profile if logged in
    initial_data = {
        'full_name': 'Alexander Wright',
        'email': 'alex.wright@quantumgrid.io',
        'phone': '+1 (415) 890-2391',
        'country': 'United States',
        'street_address': '742 Evergreen Silicon Parkway',
        'suite': 'Floor 14, Lab 9',
        'city': 'San Francisco',
        'state': 'CA',
        'zip_code': '94107',
    }
    
    if request.user.is_authenticated:
        initial_data['full_name'] = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username
        initial_data['email'] = request.user.email
        if hasattr(request.user, 'profile'):
            p = request.user.profile
            if p.phone_number: initial_data['phone'] = p.phone_number
            if p.street_address: initial_data['street_address'] = p.street_address
            if p.city: initial_data['city'] = p.city
            if p.state: initial_data['state'] = p.state
            if p.zip_code: initial_data['zip_code'] = p.zip_code
            
    if request.method == 'POST':
        if len(cart) == 0:
            messages.error(request, "Your cart is empty. Please add an available product before placing an order.")
            return redirect('cart:detail')

        full_name = request.POST.get('fullName', initial_data['full_name'])
        email = request.POST.get('corporateEmail', initial_data['email'])
        phone = request.POST.get('phoneNumber', initial_data['phone'])
        country = request.POST.get('shippingCountry', initial_data['country'])
        street_address = request.POST.get('shippingAddress', initial_data['street_address'])
        suite = request.POST.get('shippingSuite', initial_data['suite'])
        city = request.POST.get('shippingCity', initial_data['city'])
        state = request.POST.get('shippingState', initial_data['state'])
        zip_code = request.POST.get('shippingZip', initial_data['zip_code'])
        
        delivery_method = request.POST.get('delivery_method', 'Standard Insured Freight')
        delivery_fee = Decimal('1999.00') if 'Priority' in delivery_method else Decimal('0.00')
        payment_method = request.POST.get('payment_method', 'Credit / Debit')
        
        # Generate serial and tracking
        tracking_id = f"FX-{random.randint(1000000000, 9999999999)}"
        serial_number = f"SN: LH-{uuid_suffix()}"

        try:
            with transaction.atomic():
                cart_laptop_ids = [int(lid) for lid in cart.cart.keys() if str(lid).isdigit()]
                locked_laptops = {
                    str(lap.id): lap
                    for lap in Laptop.objects.select_for_update().filter(id__in=cart_laptop_ids)
                }

                validated_items = []
                subtotal = Decimal('0.00')
                for lid, item_data in cart.cart.items():
                    laptop = locked_laptops.get(str(lid))
                    qty = int(item_data.get('quantity', 0))
                    if not laptop:
                        raise ValueError("One or more products in your cart no longer exist.")
                    if not laptop.is_active or laptop.status == 'Inactive':
                        raise ValueError(f"Cannot place order: {laptop.title} is inactive or has been discontinued/replaced.")
                    if laptop.stock <= 0 or laptop.status == 'Out of Stock':
                        raise ValueError(f"Cannot place order: {laptop.title} is out of stock.")
                    if qty <= 0 or qty > laptop.stock:
                        raise ValueError(f"Cannot place order: only {laptop.stock} unit(s) of {laptop.title} available in stock.")

                    item_price = Decimal(str(item_data['price']))
                    subtotal += item_price * qty
                    validated_items.append({
                        'laptop': laptop,
                        'price': item_price,
                        'quantity': qty,
                        'specs': item_data.get('specs', ''),
                    })

                if not validated_items:
                    raise ValueError("Your cart contains no valid items.")

                tax = round(subtotal * Decimal('0.07'), 2)
                total_amount = subtotal + tax + delivery_fee

                # Create persistent Cart entity to capture cart_id (snapshot for order)
                cart_db = CartModel.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    session_key=request.session.session_key or '',
                    is_active=False,
                )

                order = Order.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    cart=cart_db,
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    country=country,
                    street_address=street_address,
                    suite=suite,
                    city=city,
                    state=state,
                    zip_code=zip_code,
                    delivery_method=delivery_method,
                    delivery_fee=delivery_fee,
                    tracking_id=tracking_id,
                    serial_number=serial_number,
                    payment_method=payment_method,
                    payment_status='Paid' if payment_method != 'Cash on Delivery' else 'Pending on Delivery',
                    status='Order Placed',
                    subtotal=subtotal,
                    tax=tax,
                    total_amount=total_amount
                )
                
                for item in validated_items:
                    lap = item['laptop']
                    OrderItem.objects.create(
                        order=order,
                        laptop=lap,
                        price=item['price'],
                        quantity=item['quantity'],
                        selected_specs=item['specs']
                    )
                    lap.stock -= item['quantity']
                    lap.save()
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect('cart:detail')
            
        cart.clear()
        messages.success(request, f"Order {order.order_number} confirmed and dispatched to hardware fulfillment queue!")
        return redirect('orders:success', order_id=order.id)
        
    context = {
        'cart': cart,
        'initial': initial_data,
        'subtotal': cart.get_subtotal(),
        'tax': cart.get_tax(),
        'total': cart.get_total_price(),
    }
    return render(request, 'orders/checkout.html', context)

def uuid_suffix():
    import uuid
    return uuid.uuid4().hex[:8].upper()

def order_success_view(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items__laptop'), id=order_id)
    return render(request, 'orders/success.html', {'order': order})

def invoice_view(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items__laptop'), id=order_id)
    return render(request, 'orders/invoice.html', {'order': order})

def api_orders_list_view(request):
    """API endpoint to list orders including their associated cart_id"""
    orders = Order.objects.all().select_related('cart', 'user').prefetch_related('items__laptop').order_by('-created_at')
    data = []
    for o in orders:
        data.append({
            'id': o.id,
            'order_number': o.order_number,
            'cart_id': o.cart_id,
            'full_name': o.full_name,
            'email': o.email,
            'status': o.status,
            'delivery_method': o.delivery_method,
            'payment_method': o.payment_method,
            'total_amount': str(o.total_amount),
            'tracking_id': o.tracking_id,
            'serial_number': o.serial_number,
            'created_at': o.created_at.isoformat() if o.created_at else None,
            'items_count': o.items.count(),
        })
    return JsonResponse({'status': 'success', 'orders': data})

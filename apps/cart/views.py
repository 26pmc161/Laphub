from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.urls import reverse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from apps.catalog.models import Laptop
from .cart import Cart

def cart_detail_view(request):
    if not request.user.is_authenticated:
        messages.info(request, "Please sign in to view your hardware cart manifest.")
        return redirect(f"{reverse('accounts:login')}?next={request.path}")
    cart = Cart(request)
    unavailable_items = cart.get_unavailable_items()
    return render(request, 'cart/cart.html', {
        'cart': cart,
        'unavailable_items': unavailable_items,
        'has_unavailable_items': len(unavailable_items) > 0,
    })

@csrf_exempt
def cart_add_view(request, laptop_id):
    is_ajax = (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest' or 
        request.POST.get('ajax') == '1' or 
        request.headers.get('Accept') == 'application/json'
    )

    if not request.user.is_authenticated:
        login_target = request.POST.get('next') or request.META.get('HTTP_REFERER') or reverse('cart:detail')
        login_url = f"{reverse('accounts:login')}?next={login_target}"
        if is_ajax:
            return JsonResponse({
                'status': 'unauthenticated',
                'login_required': True,
                'message': 'Please sign in to add items to your cart.',
                'redirect_url': login_url
            }, status=401)
        messages.warning(request, "Please sign in to add items to your cart.")
        return redirect(login_url)

    cart = Cart(request)
    laptop = get_object_or_404(Laptop, id=laptop_id)

    if not laptop.is_available_for_purchase:
        msg = f"{laptop.title} is currently unavailable or out of stock and cannot be added to your cart."
        if is_ajax:
            return JsonResponse({'status': 'error', 'message': msg}, status=400)
        messages.error(request, msg)
        return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER') or 'catalog:list')

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 0

    if quantity <= 0:
        msg = "Quantity must be at least 1."
        if is_ajax:
            return JsonResponse({'status': 'error', 'message': msg}, status=400)
        messages.error(request, msg)
        return redirect(request.META.get('HTTP_REFERER') or 'cart:detail')

    specs = request.POST.get('specs', '')
    override = request.POST.get('override', False) in (True, '1', 'true', 'True', 'on')

    existing_qty = int(cart.cart.get(str(laptop.id), {}).get('quantity', 0))
    target_qty = quantity if override else existing_qty + quantity
    if target_qty > laptop.stock:
        msg = f"Only {laptop.stock} unit(s) of {laptop.title} available in stock."
        if is_ajax:
            return JsonResponse({'status': 'error', 'message': msg}, status=400)
        messages.error(request, msg)
        return redirect(request.META.get('HTTP_REFERER') or 'cart:detail')
    
    added = cart.add(laptop=laptop, quantity=quantity, override_quantity=override, specs=specs)
    if not added:
        msg = f"{laptop.title} could not be added to your cart because it is unavailable."
        if is_ajax:
            return JsonResponse({'status': 'error', 'message': msg}, status=400)
        messages.error(request, msg)
        return redirect(request.META.get('HTTP_REFERER') or 'catalog:list')
    
    if is_ajax:
        return JsonResponse({
            'status': 'success',
            'cart_count': len(cart),
            'cart_subtotal': str(cart.get_subtotal()),
            'cart_total': str(cart.get_total_price()),
            'message': f"{laptop.title} added to cart!"
        })
        
    next_url = request.POST.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('cart:detail')

def cart_update_view(request, laptop_id):
    if not request.user.is_authenticated:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'unauthenticated', 'login_required': True, 'redirect_url': reverse('accounts:login')}, status=401)
        messages.warning(request, "Please sign in to modify your cart.")
        return redirect('accounts:login')

    cart = Cart(request)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity > 0:
        laptop = Laptop.objects.filter(id=laptop_id).first()
        if not laptop or not laptop.is_available_for_purchase:
            msg = "This product is inactive or out of stock and cannot be purchased."
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': msg}, status=400)
            messages.error(request, msg)
            return redirect('cart:detail')
        if quantity > laptop.stock:
            msg = f"Only {laptop.stock} unit(s) of {laptop.title} available in stock."
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': msg}, status=400)
            messages.error(request, msg)
            return redirect('cart:detail')

    cart.update(laptop_id=laptop_id, quantity=quantity)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'cart_count': len(cart),
            'cart_subtotal': str(cart.get_subtotal()),
            'cart_total': str(cart.get_total_price())
        })
    return redirect('cart:detail')

def cart_remove_view(request, laptop_id):
    if not request.user.is_authenticated:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'unauthenticated', 'login_required': True, 'redirect_url': reverse('accounts:login')}, status=401)
        messages.warning(request, "Please sign in to modify your cart.")
        return redirect('accounts:login')

    cart = Cart(request)
    cart.remove(laptop_id=laptop_id)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'cart_count': len(cart),
            'cart_subtotal': str(cart.get_subtotal()),
            'cart_total': str(cart.get_total_price())
        })
    return redirect('cart:detail')

from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.db.models import Q, Count
from decimal import Decimal
import json
from .models import Laptop, Brand, Category, LaptopReview
from .wishlist import Wishlist

def catalog_list_view(request):
    laptops = Laptop.objects.filter(is_active=True).select_related('brand', 'category')
    
    # Search Query
    query = request.GET.get('q', '').strip()
    if query:
        laptops = laptops.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(processor__icontains=query) |
            Q(gpu__icontains=query) |
            Q(sku__icontains=query) |
            Q(brand__name__icontains=query)
        )
        
    # Brand Filter
    selected_brands = request.GET.getlist('brand')
    if selected_brands:
        laptops = laptops.filter(brand__name__in=selected_brands)
        
    # Category Filter
    selected_category = request.GET.get('category')
    if selected_category:
        laptops = laptops.filter(category__slug=selected_category)
        
    # Deals Filter
    deals_only = request.GET.get('deals') == '1' or request.GET.get('category') == 'deals'
    if deals_only:
        laptops = laptops.filter(Q(is_hot_deal=True) | Q(discount_percent__gt=0))
        
    # In Stock Only Filter
    in_stock_only = request.GET.get('in_stock') == '1'
    if in_stock_only:
        laptops = laptops.filter(stock__gt=0, status='In Stock')
        
    # Price Max
    price_max = request.GET.get('price_max')
    if price_max:
        try:
            laptops = laptops.filter(price__lte=float(price_max))
        except ValueError:
            pass
            
    # Processor / GPU filter
    processor_filter = request.GET.get('cpu')
    if processor_filter:
        laptops = laptops.filter(processor__icontains=processor_filter)
        
    gpu_filter = request.GET.get('gpu')
    if gpu_filter:
        laptops = laptops.filter(gpu__icontains=gpu_filter)
        
    # Sorting
    sort_by = request.GET.get('sort', 'featured')
    if sort_by == 'price-asc':
        laptops = laptops.order_by('price')
    elif sort_by == 'price-desc':
        laptops = laptops.order_by('-price')
    elif sort_by == 'rating':
        laptops = laptops.order_by('-rating')
    else:
        laptops = laptops.order_by('-is_featured', '-id')
        
    total_count = laptops.count()
    all_brands = Brand.objects.annotate(
        active_laptop_count=Count('laptops', filter=Q(laptops__is_active=True))
    )
    all_categories = Category.objects.all()
    
    context = {
        'laptops': laptops,
        'total_count': total_count,
        'all_brands': all_brands,
        'all_categories': all_categories,
        'query': query,
        'selected_brands': selected_brands,
        'selected_category': selected_category,
        'in_stock_only': in_stock_only,
        'price_max': price_max or '500000',
        'sort_by': sort_by,
        'deals_only': deals_only,
    }
    return render(request, 'catalog/list.html', context)

def check_user_purchased_laptop(user, laptop):
    """
    Checks if a user has completed a purchase containing the specified laptop.
    Matches either by registered User foreign key or checkout email address.
    """
    if not user or not user.is_authenticated:
        return False
    from apps.orders.models import OrderItem
    return OrderItem.objects.filter(
        laptop=laptop
    ).filter(
        Q(order__user=user) | Q(order__email__iexact=user.email)
    ).exclude(
        order__status='Cancelled'
    ).exists()

def laptop_detail_view(request, slug):
    laptop = get_object_or_404(Laptop.objects.select_related('brand', 'category'), slug=slug, is_active=True)
    reviews = laptop.reviews.all().order_by('-created_at')
    
    # Check purchase status
    has_purchased = check_user_purchased_laptop(request.user, laptop)
    
    # Find existing review by current user if available
    user_review = None
    if request.user.is_authenticated:
        user_review = laptop.reviews.filter(user=request.user).first()
        if not user_review and request.user.username:
            user_review = laptop.reviews.filter(author_name=request.user.get_full_name() or request.user.username).first()

    # Calculate rating breakdown percentages
    total_reviews = reviews.count()
    breakdown = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    breakdown_pct = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    if total_reviews > 0:
        for r in reviews:
            if r.rating in breakdown:
                breakdown[r.rating] += 1
        for star in breakdown:
            breakdown_pct[star] = int(round((breakdown[star] / total_reviews) * 100))
        recommend_pct = int(round(((breakdown[5] + breakdown[4]) / total_reviews) * 100))
    else:
        recommend_pct = 98
        breakdown_pct = {5: 90, 4: 8, 3: 2, 2: 0, 1: 0}

    context = {
        'laptop': laptop,
        'reviews': reviews,
        'has_purchased': has_purchased,
        'user_review': user_review,
        'total_reviews': total_reviews,
        'breakdown_pct': breakdown_pct,
        'recommend_pct': recommend_pct,
    }
    return render(request, 'catalog/detail.html', context)

@csrf_exempt
def submit_review_view(request, slug):
    """
    Submits or updates a verified customer review.
    ENFORCEMENT: Only authenticated users who have purchased this laptop can review.
    """
    laptop = get_object_or_404(Laptop, slug=slug, is_active=True)
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('format') == 'json'

    if request.method != 'POST':
        return redirect('catalog:detail', slug=slug)

    # 1. Require user login
    if not request.user.is_authenticated:
        msg = "Authentication required: Please sign in to submit a hardware review."
        if is_ajax:
            return JsonResponse({'status': 'error', 'message': msg}, status=401)
        messages.error(request, msg)
        return redirect('accounts:login')

    # 2. Strict purchase verification check
    if not check_user_purchased_laptop(request.user, laptop):
        msg = "Review Access Denied: Only customers who have purchased this laptop can submit a rating and review."
        if is_ajax:
            return JsonResponse({'status': 'error', 'message': msg}, status=403)
        messages.error(request, msg)
        return redirect(f"/catalog/{slug}/#reviews")

    # 3. Process review inputs
    rating_raw = request.POST.get('rating', '5')
    comment = request.POST.get('comment', '').strip()
    role_title = request.POST.get('role_title', '').strip() or 'Verified Architect'
    author_name = request.POST.get('author_name', '').strip() or request.user.get_full_name() or request.user.username

    try:
        rating = max(1, min(5, int(rating_raw)))
    except (ValueError, TypeError):
        rating = 5

    if not comment:
        msg = "Please write your benchmark telemetry and review comments."
        if is_ajax:
            return JsonResponse({'status': 'error', 'message': msg}, status=400)
        messages.error(request, msg)
        return redirect(f"/catalog/{slug}/#reviews")

    # Save or update review linked to user and laptop
    review, created = LaptopReview.objects.update_or_create(
        laptop=laptop,
        user=request.user,
        defaults={
            'author_name': author_name,
            'role_title': role_title,
            'rating': rating,
            'comment': comment,
            'is_verified_purchaser': True,
        }
    )

    # Recalculate average rating and review count for the product
    all_reviews = laptop.reviews.all()
    count = all_reviews.count()
    if count > 0:
        avg_rating = sum(r.rating for r in all_reviews) / Decimal(count)
        laptop.rating = Decimal(str(round(avg_rating, 1)))
        laptop.review_count = count
        laptop.save(update_fields=['rating', 'review_count'])

    success_msg = "Your verified hardware review and benchmark have been published!" if created else "Your verified review has been successfully updated!"

    if is_ajax:
        return JsonResponse({
            'status': 'success',
            'message': success_msg,
            'review': {
                'id': review.id,
                'author_name': review.author_name,
                'role_title': review.role_title,
                'rating': review.rating,
                'comment': review.comment,
                'created_at': review.created_at.strftime('%b %d, %Y'),
            },
            'new_laptop_rating': str(laptop.rating),
            'new_review_count': laptop.review_count
        })

    messages.success(request, success_msg)
    return redirect(f"/catalog/{slug}/#reviews")

def api_brands_view(request):
    """API endpoint to fetch all brands (id, name, description)"""
    brands = Brand.objects.all().order_by('name')
    data = [{
        'id': b.id,
        'name': b.name,
        'slug': b.slug,
        'tier_label': b.tier_label,
        'icon_name': b.icon_name,
        'description': b.description,
    } for b in brands]
    return JsonResponse({'status': 'success', 'brands': data})

def api_categories_view(request):
    """API endpoint to fetch all categories (id, name, description)"""
    categories = Category.objects.all().order_by('name')
    data = [{
        'id': c.id,
        'name': c.name,
        'slug': c.slug,
        'badge_text': c.badge_text,
        'description': c.description,
    } for c in categories]
    return JsonResponse({'status': 'success', 'categories': data})

@csrf_exempt
def api_products_view(request):
    """
    API endpoint for Products/Laptops:
    - GET: list products with brand_id, category_id, and nested brand/category details.
    - POST: create product using brand_id and category_id.
    """
    if request.method == 'POST':
        try:
            if request.content_type == 'application/json':
                payload = json.loads(request.body.decode('utf-8'))
            else:
                payload = request.POST.dict()
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': f'Invalid request body: {str(e)}'}, status=400)

        title = (payload.get('title') or payload.get('product_name') or payload.get('name') or '').strip()
        sku = payload.get('sku', '').strip()
        brand_id = payload.get('brand_id')
        category_id = payload.get('category_id')

        if not title or len(title) < 2 or len(title) > 255 or not any(ch.isalnum() for ch in title) or '<' in title or '>' in title:
            return JsonResponse({'status': 'error', 'message': 'A valid product name (2-255 alphanumeric characters) is required.'}, status=400)
        if not sku:
            return JsonResponse({'status': 'error', 'message': 'SKU is required.'}, status=400)

        if not brand_id or not category_id:
            return JsonResponse({'status': 'error', 'message': 'brand_id and category_id are required foreign keys.'}, status=400)

        if Laptop.objects.filter(sku=sku, is_active=True).exists():
            return JsonResponse({'status': 'error', 'message': f"Active product with SKU '{sku}' already exists."}, status=400)

        try:
            brand = Brand.objects.get(id=int(brand_id))
        except (Brand.DoesNotExist, ValueError):
            return JsonResponse({'status': 'error', 'message': f'Brand with ID {brand_id} not found.'}, status=404)

        try:
            category = Category.objects.get(id=int(category_id))
        except (Category.DoesNotExist, ValueError):
            return JsonResponse({'status': 'error', 'message': f'Category with ID {category_id} not found.'}, status=404)

        try:
            price = Decimal(str(payload.get('price', '1999.00')))
        except Exception:
            price = Decimal('1999.00')

        stock = int(payload.get('stock', 10))

        product = Laptop.objects.create(
            title=title,
            sku=sku,
            brand=brand,
            category=category,
            price=price,
            stock=stock,
            processor=payload.get('processor', 'Intel Core Ultra 7'),
            gpu=payload.get('gpu', 'RTX 4070 8GB'),
            ram=payload.get('ram', '32GB DDR5'),
            storage=payload.get('storage', '1TB NVMe'),
            display=payload.get('display', '16-inch 2.5K OLED 240Hz'),
            description=payload.get('description', ''),
            main_image=payload.get('main_image', 'https://example.com/laptop.png')
        )

        return JsonResponse({
            'status': 'success',
            'product': {
                'id': product.id,
                'title': product.title,
                'product_name': product.title,
                'sku': product.sku,
                'brand_id': product.brand_id,
                'category_id': product.category_id,
                'price': str(product.price),
                'stock': product.stock
            }
        }, status=201)

    # GET request: return active products with foreign key references and joined brand/category objects
    products = Laptop.objects.filter(is_active=True).select_related('brand', 'category').order_by('-id')
    data = [{
        'id': p.id,
        'title': p.title,
        'product_name': p.title,
        'slug': p.slug,
        'sku': p.sku,
        'price': str(p.price),
        'stock': p.stock,
        'status': p.status,
        'is_active': p.is_active,
        'brand_id': p.brand_id,
        'category_id': p.category_id,
        'brand': {
            'id': p.brand.id,
            'name': p.brand.name,
            'description': p.brand.description,
        },
        'category': {
            'id': p.category.id,
            'name': p.category.name,
            'description': p.category.description,
        },
        'processor': p.processor,
        'gpu': p.gpu,
        'ram': p.ram,
        'storage': p.storage,
        'display': p.display,
        'main_image': p.main_image,
        'is_featured': p.is_featured,
        'is_hot_deal': p.is_hot_deal,
    } for p in products]

    return JsonResponse({'status': 'success', 'products': data})


def wishlist_view(request):
    """
    Renders the Hardware Wishlist page displaying all saved systems.
    """
    if not (request.user and request.user.is_authenticated):
        messages.info(request, "Please sign in to view your saved hardware wishlist.")
        return redirect(f"{reverse('accounts:login')}?next={request.path}")

    w = Wishlist(request)
    laptops = w.get_items()
    context = {
        'laptops': laptops,
        'wishlist_count': len(w),
    }
    return render(request, 'catalog/wishlist.html', context)


@csrf_exempt
def toggle_wishlist_view(request, laptop_id):
    """
    Toggles a laptop into or out of the session-based wishlist.
    Requires user authentication.
    """
    is_ajax = (
        request.headers.get('x-requested-with') == 'XMLHttpRequest' or 
        request.POST.get('ajax') == '1' or 
        request.GET.get('ajax') == '1' or
        request.headers.get('Accept') == 'application/json'
    )
    
    if not (request.user and request.user.is_authenticated):
        referer = request.META.get('HTTP_REFERER') or reverse('catalog:wishlist')
        login_url = f"{reverse('accounts:login')}?next={referer}"
        if is_ajax:
            return JsonResponse({
                'status': 'unauthenticated',
                'login_required': True,
                'message': 'Please sign in to save items to your wishlist.',
                'redirect_url': login_url
            }, status=401)
        messages.warning(request, "Please sign in to save items to your wishlist.")
        return redirect(login_url)

    w = Wishlist(request)
    laptop = get_object_or_404(Laptop, id=laptop_id)

    # Allow removing an already-saved item, but block adding inactive/out-of-stock products
    if laptop.id not in w and not laptop.is_available_for_purchase:
        msg = f"{laptop.title} is unavailable or out of stock and cannot be added to your wishlist."
        if is_ajax:
            return JsonResponse({
                'status': 'error',
                'message': msg,
                'laptop_id': laptop.id,
            }, status=400)
        messages.error(request, msg)
        referer = request.META.get('HTTP_REFERER')
        if referer:
            return redirect(referer)
        return redirect('catalog:list')

    action = w.toggle(laptop.id)
    
    if is_ajax:
        return JsonResponse({
            'status': 'success',
            'action': action,
            'count': len(w),
            'laptop_id': laptop.id,
            'message': f"{laptop.title} {'saved to wishlist' if action == 'added' else 'removed from wishlist'}!"
        })
    
    messages.success(request, f"{laptop.title} {'saved to wishlist' if action == 'added' else 'removed from wishlist'}!")
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('catalog:wishlist')


@csrf_exempt
def remove_from_wishlist_view(request, laptop_id):
    """
    Explicitly removes an item from the wishlist.
    Requires user authentication.
    """
    is_ajax = (
        request.headers.get('x-requested-with') == 'XMLHttpRequest' or 
        request.POST.get('ajax') == '1' or 
        request.GET.get('ajax') == '1' or
        request.headers.get('Accept') == 'application/json'
    )
    
    if not (request.user and request.user.is_authenticated):
        login_url = f"{reverse('accounts:login')}?next={reverse('catalog:wishlist')}"
        if is_ajax:
            return JsonResponse({
                'status': 'unauthenticated',
                'login_required': True,
                'message': 'Please sign in to manage your wishlist.',
                'redirect_url': login_url
            }, status=401)
        messages.warning(request, "Please sign in to manage your wishlist.")
        return redirect(login_url)

    w = Wishlist(request)
    w.remove(laptop_id)
    
    if is_ajax:
        return JsonResponse({
            'status': 'success',
            'count': len(w),
            'laptop_id': laptop_id,
            'message': 'Hardware configuration removed from wishlist.'
        })
    
    messages.info(request, 'Item removed from wishlist.')
    return redirect('catalog:wishlist')



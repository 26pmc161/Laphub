import os
import uuid
from decimal import Decimal, InvalidOperation
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.db.models import Sum, Count, Q
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.conf import settings
from django.core.files.storage import default_storage
from apps.catalog.models import Laptop, Brand, Category, LaptopImage
from apps.orders.models import Order

DEFAULT_LAPTOP_IMAGE = 'https://lh3.googleusercontent.com/aida-public/AB6AXuAQfleqtzL5v3bAS3nPyRb2Yk9_5MJQ5UUj6hzyoZx-1SGyp8yb23G9MpK2Qnn778usBRB3iXo2U36pn4UXeT7qLmsHzmf1dEVxXbGif-I9KwAhI7USeMmrRE7MbesDeWU6eZ5Uq8mUXwSQrqLBQagobvijw2Kwn4g-JQw3AuuhW5rxp5VictnxXlOl36S4dYSqvYYVox5QFpT2JgveCGJrKJimXbQ_TDHBEgGmvbOuG5axZsmKP24lbw'


def validate_product_name(raw_name):
    """
    Validates and normalizes a product name/title.
    Returns (cleaned_name, error_message).
    """
    name = (raw_name or '').strip()
    if not name:
        return '', "Product name is required and cannot be empty."
    if len(name) < 2:
        return '', "Product name must be at least 2 characters long."
    if len(name) > 255:
        return '', "Product name cannot exceed 255 characters."
    if '<' in name or '>' in name or any(ord(ch) < 32 for ch in name):
        return '', "Product name contains invalid characters."
    if not any(ch.isalnum() for ch in name):
        return '', "Product name must contain at least one letter or number."
    return name, None

def handle_image_input(request, file_key='main_image_file', url_key='main_image', current_url=''):
    """
    Handles uploaded file or image URL.
    Returns the final image URL or path.
    """
    uploaded_file = request.FILES.get(file_key)
    if uploaded_file:
        ext = os.path.splitext(uploaded_file.name)[1].lower() or '.png'
        filename = f"laptops/{uuid.uuid4().hex[:12]}{ext}"
        saved_path = default_storage.save(filename, uploaded_file)
        return settings.MEDIA_URL + saved_path

    url_val = request.POST.get(url_key, '').strip()
    if url_val:
        return url_val

    return current_url or DEFAULT_LAPTOP_IMAGE

def handle_gallery_images(request, laptop, files_key='gallery_image_files', urls_key='gallery_image_urls'):
    """
    Handles saving multiple uploaded files and/or remote URLs as LaptopImage instances.
    """
    # 1. Multiple uploaded image files
    uploaded_files = request.FILES.getlist(files_key)
    for f in uploaded_files:
        if not f.name:
            continue
        ext = os.path.splitext(f.name)[1].lower() or '.png'
        filename = f"laptops/gallery_{uuid.uuid4().hex[:12]}{ext}"
        saved_path = default_storage.save(filename, f)
        img_url = settings.MEDIA_URL + saved_path
        LaptopImage.objects.create(laptop=laptop, image_url=img_url)

    # 2. Batch image URLs (newline or comma-separated)
    raw_urls = request.POST.get(urls_key, '').strip()
    if raw_urls:
        lines = [line.strip() for line in raw_urls.replace(',', '\n').split('\n') if line.strip()]
        for u in lines:
            if u.startswith('http://') or u.startswith('https://') or u.startswith('/media/'):
                LaptopImage.objects.create(laptop=laptop, image_url=u)


def admin_dashboard_view(request):
    # Calculations for Bento KPI cards (active inventory only)
    total_revenue = Order.objects.exclude(status='Cancelled').aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('31948360.00')
    total_inventory_units = Laptop.objects.filter(is_active=True).aggregate(Sum('stock'))['stock__sum'] or 0
    sku_count = Laptop.objects.filter(is_active=True).count()
    brand_count = Brand.objects.count()
    processing_orders_count = Order.objects.filter(status__in=['Order Placed', 'Payment Verified', 'Benchmarking & QA', 'Dispatched (FedEx)']).count() or 38
    registered_users_count = User.objects.count() + 8918
    
    # Inventory list with optional filters (active first, then archived/inactive)
    laptops = Laptop.objects.all().select_related('brand', 'category', 'replaced_by').order_by('-is_active', '-id')
    
    brand_filter = request.GET.get('brand')
    if brand_filter and brand_filter != 'All':
        laptops = laptops.filter(brand__name__icontains=brand_filter)
        
    stock_filter = request.GET.get('stock')
    if stock_filter == 'in_stock':
        laptops = laptops.filter(is_active=True, stock__gte=10)
    elif stock_filter == 'low_stock':
        laptops = laptops.filter(is_active=True, stock__gt=0, stock__lt=10)
    elif stock_filter == 'out_of_stock':
        laptops = laptops.filter(is_active=True, stock=0)
    elif stock_filter == 'inactive':
        laptops = laptops.filter(is_active=False)
        
    sku_search = request.GET.get('search', '').strip()
    if sku_search:
        laptops = laptops.filter(
            Q(title__icontains=sku_search) | 
            Q(sku__icontains=sku_search) | 
            Q(processor__icontains=sku_search)
        )
        
    # Orders pipeline
    orders = Order.objects.all().order_by('-created_at')[:10]
    
    brands = Brand.objects.all()
    categories = Category.objects.all()
    
    context = {
        'total_revenue': total_revenue,
        'total_inventory_units': total_inventory_units,
        'sku_count': sku_count,
        'brand_count': brand_count,
        'processing_orders_count': processing_orders_count,
        'registered_users_count': registered_users_count,
        'laptops': laptops,
        'orders': orders,
        'brands': brands,
        'categories': categories,
        'current_brand': brand_filter or 'All',
        'current_stock': stock_filter or 'All',
        'search_term': sku_search,
    }
    return render(request, 'admin_portal/dashboard.html', context)

@csrf_exempt
def add_laptop_view(request):
    if request.method == 'POST':
        raw_title = request.POST.get('title') or request.POST.get('product_name') or request.POST.get('name') or ''
        title, name_error = validate_product_name(raw_title)
        sku = request.POST.get('sku', '').strip()
        brand_id_val = request.POST.get('brand_id')
        brand_name = request.POST.get('brand', 'ASUS ROG').strip()
        category_id_val = request.POST.get('category_id')
        category_name = request.POST.get('category', 'Extreme Gaming').strip()
        stock_val = request.POST.get('stock', '20')
        specs = request.POST.get('specs', 'Intel Core Ultra 9 / RTX 4090').strip()
        price_val = request.POST.get('price', '199990.00').strip()
        
        processor = request.POST.get('processor', '').strip()
        gpu = request.POST.get('gpu', '').strip()
        ram = request.POST.get('ram', '').strip() or '32GB DDR5'
        storage = request.POST.get('storage', '').strip() or '1TB NVMe Gen4'
        display = request.POST.get('display', '').strip() or '16-inch 2.5K OLED 240Hz'
        description = request.POST.get('description', '').strip()

        if name_error:
            messages.error(request, name_error)
            return redirect('admin_portal:dashboard')

        if not sku:
            messages.error(request, "Product SKU is required to register hardware.")
            return redirect('admin_portal:dashboard')

        if Laptop.objects.filter(sku=sku, is_active=True).exists():
            messages.error(request, f"Hardware with SKU '{sku}' is already registered in the active inventory.")
            return redirect('admin_portal:dashboard')

        # Resolve brand flexibly by brand_id (FK), exact/case-insensitive name, slug, or create
        brand = None
        if brand_id_val and str(brand_id_val).isdigit():
            brand = Brand.objects.filter(id=int(brand_id_val)).first()
        if not brand and brand_name.isdigit():
            brand = Brand.objects.filter(id=int(brand_name)).first()
        if not brand:
            brand = Brand.objects.filter(name__iexact=brand_name).first()
        if not brand:
            brand = Brand.objects.filter(slug=slugify(brand_name)).first()
        if not brand:
            brand = Brand.objects.create(name=brand_name)

        # Resolve category flexibly by category_id (FK), exact/case-insensitive name, slug, or create
        category = None
        if category_id_val and str(category_id_val).isdigit():
            category = Category.objects.filter(id=int(category_id_val)).first()
        if not category and category_name.isdigit():
            category = Category.objects.filter(id=int(category_name)).first()
        if not category:
            category = Category.objects.filter(name__iexact=category_name).first()
        if not category:
            category = Category.objects.filter(slug=slugify(category_name)).first()
        if not category:
            category = Category.objects.create(name=category_name)

        # Parse stock and price safely
        try:
            stock = max(0, int(stock_val))
        except (ValueError, TypeError):
            stock = 10

        try:
            price = Decimal(price_val)
        except Exception:
            price = Decimal('99990.00')

        # Split specs into processor and gpu if not explicitly passed
        if not processor or not gpu:
            parts = specs.split('/')
            if not processor:
                processor = parts[0].strip() if len(parts) > 0 and parts[0].strip() else 'Intel Core Ultra 7'
            if not gpu:
                gpu = parts[1].strip() if len(parts) > 1 and parts[1].strip() else 'NVIDIA GeForce RTX 4070'

        # Image processing
        main_image = handle_image_input(request, 'main_image_file', 'main_image', DEFAULT_LAPTOP_IMAGE)
        image_thumb1 = request.POST.get('image_thumb1', '').strip() or None
        image_thumb2 = request.POST.get('image_thumb2', '').strip() or None

        is_featured = request.POST.get('is_featured') in ('1', 'on', 'true')
        is_hot_deal = request.POST.get('is_hot_deal') in ('1', 'on', 'true')

        new_laptop = Laptop.objects.create(
            title=title,
            sku=sku,
            brand=brand,
            category=category,
            stock=stock,
            price=price,
            processor=processor,
            gpu=gpu,
            ram=ram,
            storage=storage,
            display=display,
            description=description,
            main_image=main_image,
            image_thumb1=image_thumb1,
            image_thumb2=image_thumb2,
            is_featured=is_featured,
            is_hot_deal=is_hot_deal,
        )
        # Process additional multiple gallery images (files and URLs)
        handle_gallery_images(request, new_laptop, files_key='gallery_image_files', urls_key='gallery_image_urls')

        messages.success(request, f"Hardware SKU {sku} successfully onboarded to warehouse node!")
        
    return redirect('admin_portal:dashboard')

@csrf_exempt
def edit_laptop_view(request, laptop_id):
    """
    Handles fetching and replacing an existing laptop in the admin portal.
    - GET: returns JSON for modal populating.
    - POST: treats editing as a transactional product replacement:
      marks the old product Inactive (retaining its record & order history),
      creates a new product record with a new unique Product ID and In Stock status,
      and links old_laptop.replaced_by -> new_laptop.
    """
    laptop = get_object_or_404(Laptop, id=laptop_id)

    is_ajax = (
        request.headers.get('x-requested-with') == 'XMLHttpRequest'
        or request.GET.get('format') == 'json'
        or 'application/json' in request.headers.get('accept', '')
    )

    if request.method == 'GET':
        if not laptop.is_active:
            return JsonResponse({
                'status': 'error',
                'message': f"Hardware SKU {laptop.sku} is inactive/archived and cannot be edited."
            }, status=400)

        gallery_images = [
            {'id': img.id, 'url': img.image_url, 'caption': img.caption or ''}
            for img in laptop.gallery_images.all().order_by('display_order', 'id')
        ]
        return JsonResponse({
            'status': 'success',
            'laptop': {
                'id': laptop.id,
                'title': laptop.title,
                'product_name': laptop.title,
                'sku': laptop.sku,
                'brand_id': laptop.brand_id,
                'brand_name': laptop.brand.name if laptop.brand else '',
                'category_id': laptop.category_id,
                'category_name': laptop.category.name if laptop.category else '',
                'price': str(laptop.price),
                'original_price': str(laptop.original_price or ''),
                'discount_percent': laptop.discount_percent,
                'stock': laptop.stock,
                'status': laptop.status,
                'is_active': laptop.is_active,
                'processor': laptop.processor,
                'gpu': laptop.gpu,
                'ram': laptop.ram,
                'storage': laptop.storage,
                'display': laptop.display,
                'description': laptop.description,
                'main_image': laptop.main_image,
                'image_thumb1': laptop.image_thumb1 or '',
                'image_thumb2': laptop.image_thumb2 or '',
                'gallery_images': gallery_images,
                'is_featured': laptop.is_featured,
                'is_hot_deal': laptop.is_hot_deal,
            }
        })

    if request.method == 'POST':
        raw_title = request.POST.get('title') or request.POST.get('product_name') or request.POST.get('name') or ''
        title, name_error = validate_product_name(raw_title)
        sku = request.POST.get('sku', '').strip()
        brand_id_val = request.POST.get('brand_id')
        brand_name = request.POST.get('brand', '').strip()
        category_id_val = request.POST.get('category_id')
        category_name = request.POST.get('category', '').strip()
        stock_val = request.POST.get('stock')
        price_val = request.POST.get('price', '').strip()
        original_price_val = request.POST.get('original_price', '').strip()
        discount_val = request.POST.get('discount_percent', '').strip()

        processor = request.POST.get('processor', '').strip()
        gpu = request.POST.get('gpu', '').strip()
        ram = request.POST.get('ram', '').strip()
        storage = request.POST.get('storage', '').strip()
        display = request.POST.get('display', '').strip()
        description = request.POST.get('description')

        if name_error:
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': name_error}, status=400)
            messages.error(request, name_error)
            return redirect('admin_portal:dashboard')

        if not sku:
            msg = "Product SKU is required."
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': msg}, status=400)
            messages.error(request, msg)
            return redirect('admin_portal:dashboard')

        try:
            with transaction.atomic():
                old_laptop = get_object_or_404(Laptop.objects.select_for_update(), id=laptop_id)

                if not old_laptop.is_active:
                    raise ValueError(f"Hardware unit {old_laptop.sku} (ID #{old_laptop.id}) is already inactive/archived.")

                # Prevent duplicate active SKU collision with other active products
                if Laptop.objects.filter(sku=sku, is_active=True).exclude(id=old_laptop.id).exists():
                    raise ValueError(f"Another active hardware node with SKU '{sku}' already exists.")

                # Brand resolution (fallback to existing brand)
                brand = None
                if brand_id_val and str(brand_id_val).isdigit():
                    brand = Brand.objects.filter(id=int(brand_id_val)).first()
                if not brand and brand_name:
                    brand = Brand.objects.filter(name__iexact=brand_name).first() or Brand.objects.create(name=brand_name)
                if not brand:
                    brand = old_laptop.brand

                # Category resolution (fallback to existing category)
                category = None
                if category_id_val and str(category_id_val).isdigit():
                    category = Category.objects.filter(id=int(category_id_val)).first()
                if not category and category_name:
                    category = Category.objects.filter(name__iexact=category_name).first() or Category.objects.create(name=category_name)
                if not category:
                    category = old_laptop.category

                # Parse and validate stock
                if stock_val is not None and str(stock_val).strip() != '':
                    try:
                        new_stock = int(str(stock_val).strip())
                    except ValueError:
                        raise ValueError("Stock quantity must be a valid integer.")
                    if new_stock < 0:
                        raise ValueError("Stock quantity cannot be negative.")
                else:
                    new_stock = old_laptop.stock if old_laptop.stock > 0 else 1

                # Parse and validate price
                if price_val:
                    try:
                        new_price = Decimal(price_val)
                    except (InvalidOperation, ValueError):
                        raise ValueError("Unit price must be a valid decimal number.")
                    if new_price <= 0:
                        raise ValueError("Unit price must be greater than zero.")
                else:
                    new_price = old_laptop.price

                # Parse optional original price
                if original_price_val:
                    try:
                        new_original_price = Decimal(original_price_val)
                    except (InvalidOperation, ValueError):
                        raise ValueError("Original price must be a valid decimal number.")
                elif 'original_price' in request.POST:
                    new_original_price = None
                else:
                    new_original_price = old_laptop.original_price

                if discount_val != '':
                    try:
                        new_discount = max(0, min(99, int(discount_val)))
                    except ValueError:
                        raise ValueError("Discount percent must be a valid integer.")
                else:
                    new_discount = old_laptop.discount_percent

                new_main_image = handle_image_input(request, 'main_image_file', 'main_image', old_laptop.main_image)
                if 'image_thumb1' in request.POST:
                    thumb1 = request.POST.get('image_thumb1', '').strip() or None
                else:
                    thumb1 = old_laptop.image_thumb1

                if 'image_thumb2' in request.POST:
                    thumb2 = request.POST.get('image_thumb2', '').strip() or None
                else:
                    thumb2 = old_laptop.image_thumb2

                new_is_featured = (
                    request.POST.get('is_featured') in ('1', 'on', 'true')
                    if 'is_featured' in request.POST or 'title' in request.POST
                    else old_laptop.is_featured
                )
                new_is_hot_deal = (
                    request.POST.get('is_hot_deal') in ('1', 'on', 'true')
                    if 'is_hot_deal' in request.POST or 'title' in request.POST
                    else old_laptop.is_hot_deal
                )

                # Step 1: Deactivate the old product inside the transaction
                # (also frees its SKU under the unique_active_laptop_sku constraint)
                old_laptop.is_active = False
                old_laptop.status = 'Inactive'
                old_laptop.save(update_fields=['is_active', 'status'])

                # Step 2: Create the replacement product with a new unique Product ID
                new_status = 'In Stock' if new_stock > 0 else 'Out of Stock'
                new_laptop = Laptop.objects.create(
                    title=title,
                    sku=sku,
                    brand=brand,
                    category=category,
                    price=new_price,
                    original_price=new_original_price,
                    discount_percent=new_discount,
                    stock=new_stock,
                    status=new_status,
                    is_active=True,
                    is_featured=new_is_featured,
                    is_hot_deal=new_is_hot_deal,
                    processor=processor or old_laptop.processor,
                    gpu=gpu or old_laptop.gpu,
                    ram=ram or old_laptop.ram,
                    storage=storage or old_laptop.storage,
                    display=display or old_laptop.display,
                    operating_system=old_laptop.operating_system,
                    chassis_dimensions=old_laptop.chassis_dimensions,
                    battery_thermals=old_laptop.battery_thermals,
                    io_ports=old_laptop.io_ports,
                    main_image=new_main_image,
                    image_thumb1=thumb1,
                    image_thumb2=thumb2,
                    image_thumb3=old_laptop.image_thumb3,
                    image_thumb4=old_laptop.image_thumb4,
                    rating=old_laptop.rating,
                    review_count=old_laptop.review_count,
                    geekbench_score=old_laptop.geekbench_score,
                    description=description.strip() if description is not None else old_laptop.description,
                )

                # Step 3: Link old product to its replacement product
                old_laptop.replaced_by = new_laptop
                old_laptop.save(update_fields=['replaced_by'])

                # Step 4: Carry over retained gallery images to the new product
                # (preserving old_laptop's gallery images untouched for history)
                delete_ids = request.POST.getlist('delete_gallery_image_ids')
                if not delete_ids:
                    raw_del = request.POST.get('delete_gallery_image_ids', '')
                    if raw_del:
                        delete_ids = [i.strip() for i in raw_del.split(',') if i.strip().isdigit()]
                delete_id_set = {int(i) for i in delete_ids if str(i).isdigit()}

                for img in old_laptop.gallery_images.all().order_by('display_order', 'id'):
                    if img.id not in delete_id_set:
                        LaptopImage.objects.create(
                            laptop=new_laptop,
                            image_url=img.image_url,
                            caption=img.caption,
                            display_order=img.display_order,
                        )

                # Step 5: Process newly added gallery uploads / URLs onto new product
                handle_gallery_images(request, new_laptop, files_key='gallery_image_files', urls_key='gallery_image_urls')

        except Exception as exc:
            err_msg = str(exc) or "Failed to replace product; transaction rolled back."
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': err_msg}, status=400)
            messages.error(request, err_msg)
            return redirect('admin_portal:dashboard')

        success_msg = (
            f"Product replaced: old ID #{old_laptop.id} marked Inactive; "
            f"new ID #{new_laptop.id} ({new_laptop.sku} - {new_laptop.title}) is now {new_laptop.status}!"
        )
        if is_ajax:
            return JsonResponse({
                'status': 'success',
                'message': success_msg,
                'old_laptop_id': old_laptop.id,
                'new_laptop_id': new_laptop.id,
                'new_sku': new_laptop.sku,
                'new_status': new_laptop.status,
            })
        messages.success(request, success_msg)

    return redirect('admin_portal:dashboard')

@csrf_exempt
def delete_laptop_view(request, laptop_id):
    if request.method == 'POST':
        with transaction.atomic():
            laptop = get_object_or_404(Laptop.objects.select_for_update(), id=laptop_id)
            sku = laptop.sku
            title = laptop.title
            laptop.is_active = False
            laptop.status = 'Inactive'
            laptop.save(update_fields=['is_active', 'status'])

        msg = f"Hardware unit {sku} ({title}) marked as Inactive (soft deleted). Order history preserved."
        is_ajax = (
            request.headers.get('x-requested-with') == 'XMLHttpRequest'
            or request.GET.get('format') == 'json'
            or 'application/json' in request.headers.get('accept', '')
        )
        if is_ajax:
            return JsonResponse({
                'status': 'success',
                'message': msg,
                'sku': sku,
                'title': title,
                'laptop_id': laptop_id,
                'laptop_status': laptop.status,
                'is_active': laptop.is_active,
            })

        messages.info(request, msg)
    return redirect('admin_portal:dashboard')

@csrf_exempt
def update_stock_view(request, laptop_id):
    if request.method == 'POST':
        with transaction.atomic():
            laptop = get_object_or_404(Laptop.objects.select_for_update(), id=laptop_id)
            if not laptop.is_active:
                messages.error(request, f"Cannot update stock for inactive hardware unit {laptop.sku}.")
                return redirect('admin_portal:dashboard')

            action = request.POST.get('action')
            if action == 'add':
                laptop.stock += 5
            elif action == 'sub' and laptop.stock > 0:
                laptop.stock -= 1
            elif 'stock' in request.POST:
                try:
                    laptop.stock = max(0, int(request.POST.get('stock', laptop.stock)))
                except (ValueError, TypeError):
                    messages.error(request, "Invalid stock quantity.")
                    return redirect('admin_portal:dashboard')
            laptop.save()
        messages.success(request, f"Stock for {laptop.sku} updated to {laptop.stock} units ({laptop.status}).")
    return redirect('admin_portal:dashboard')

@csrf_exempt
def update_order_status_view(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('status')
        if new_status:
            order.status = new_status
            order.save()
            messages.success(request, f"Order {order.order_number} status changed to {new_status}.")
    return redirect('admin_portal:dashboard')

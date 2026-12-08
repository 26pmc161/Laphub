from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q
from django.utils.dateparse import parse_date
from apps.orders.models import Order
from .models import UserProfile

def calculate_age(dob, today=None):
    today = today or date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def validate_dob(dob_raw):
    """
    Parses and validates a YYYY-MM-DD date of birth string.
    Returns (parsed_date, error_message).
    """
    dob_str = (dob_raw or '').strip()
    if not dob_str:
        return None, "Date of birth is required."
    parsed = parse_date(dob_str)
    if not parsed:
        return None, "Invalid date of birth format. Please use YYYY-MM-DD."
    today = date.today()
    if parsed >= today:
        return None, "Date of birth cannot be today or in the future."
    if parsed.year < 1900:
        return None, "Please enter a valid date of birth on or after 1900-01-01."
    return parsed, None


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_portal:dashboard')
        return redirect('accounts:dashboard')
        
    if request.method == 'POST':
        login_input = request.POST.get('email_or_username', '').strip()
        password = request.POST.get('password', '')

        # Try username or email
        user = authenticate(request, username=login_input, password=password)
        if not user and login_input:
            user_obj = User.objects.filter(email__iexact=login_input).first()
            if user_obj:
                user = authenticate(request, username=user_obj.username, password=password)

        if not user:
            messages.error(request, "Invalid authentication credentials. Please verify email/password.")
            return render(request, 'accounts/login.html')

        # Admin / staff accounts do not require DOB age verification
        if not (user.is_staff or user.is_superuser):
            # Backend age verification from DOB stored in database
            user_dob = None
            if hasattr(user, 'profile'):
                user_dob = user.profile.dob

            if not user_dob or user_dob >= date.today() or user_dob.year < 1900:
                messages.error(request, "Access Denied! Date of birth is missing or invalid for this account.")
                return render(request, 'accounts/login.html')

            age = calculate_age(user_dob)
            if age < 25:
                messages.error(request, "Access Denied! You must be at least 25 years old to log in.")
                return render(request, 'accounts/login.html')
            if age > 40:
                messages.error(request, "Access Denied! Only users aged 25 to 40 are eligible to log in.")
                return render(request, 'accounts/login.html')

        login(request, user)
        messages.success(request, f"Welcome back, {user.first_name or user.username}!")
        if user.is_staff or user.is_superuser:
            return redirect('admin_portal:dashboard')
        next_url = request.POST.get('next') or request.GET.get('next')
        if next_url and next_url != request.path and not next_url.startswith('/accounts/login'):
            return redirect(next_url)
        return redirect('accounts:dashboard')
            
    return render(request, 'accounts/login.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
        
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        dob_raw = request.POST.get('dob', '').strip()
        password = request.POST.get('password', '')
        
        if not email or not password or not name or not phone or not dob_raw:
            messages.error(request, "All fields marked with an asterisk are mandatory.")
            return render(request, 'accounts/register.html')

        if len(name) < 2 or not any(ch.isalnum() for ch in name):
            messages.error(request, "Please enter a valid full legal name (at least 2 characters).")
            return render(request, 'accounts/register.html')

        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Please enter a valid email address.")
            return render(request, 'accounts/register.html')

        if sum(ch.isdigit() for ch in phone) < 7:
            messages.error(request, "Please enter a valid phone number with at least 7 digits.")
            return render(request, 'accounts/register.html')

        parsed_dob, dob_error = validate_dob(dob_raw)
        if dob_error:
            messages.error(request, dob_error)
            return render(request, 'accounts/register.html')

        if len(password) < 6:
            messages.error(request, "Password must be at least 6 characters long.")
            return render(request, 'accounts/register.html')
            
        if User.objects.filter(Q(username__iexact=email) | Q(email__iexact=email)).exists():
            messages.error(request, "An account with this email address already exists. Please log in.")
            return render(request, 'accounts/register.html')
            
        first_name = name.split()[0]
        last_name = ' '.join(name.split()[1:]) if len(name.split()) > 1 else ''
        
        with transaction.atomic():
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            # Profile is created via post_save signal
            if hasattr(user, 'profile'):
                user.profile.phone_number = phone
                user.profile.dob = parsed_dob
                user.profile.save()
            
        messages.success(request, f"Account successfully created for {name}! Please sign in to continue.")
        login_url = reverse('accounts:login')
        next_url = request.POST.get('next') or request.GET.get('next')
        if next_url and next_url != request.path and not next_url.startswith('/accounts/register'):
            return redirect(f"{login_url}?next={next_url}")
        return redirect(login_url)
        
    return render(request, 'accounts/register.html')

def logout_view(request):
    logout(request)
    messages.info(request, "You have been securely signed out of LapHub.")
    return redirect('core:home')

def dashboard_view(request):
    user = request.user
    # Fetch orders for this user or demo orders if guest/demo
    if user.is_authenticated:
        orders = Order.objects.filter(user=user).prefetch_related('items__laptop').order_by('-created_at')
    else:
        orders = Order.objects.all().prefetch_related('items__laptop').order_by('-created_at')
        
    active_order = orders.filter(status__in=['Order Placed', 'Payment Verified', 'Benchmarking & QA', 'Dispatched (FedEx)', 'Out for Delivery']).first()
    if not active_order and orders.exists():
        active_order = orders.first()
        
    past_orders = orders.exclude(id=active_order.id) if active_order else orders
    
    # Profile information
    profile = None
    if user.is_authenticated and hasattr(user, 'profile'):
        profile = user.profile
        
    context = {
        'user': user,
        'profile': profile,
        'active_order': active_order,
        'past_orders': past_orders,
        'orders_count': orders.count(),
    }
    return render(request, 'accounts/dashboard.html', context)

def cancel_order_view(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        if order.status in ['Delivered', 'Cancelled']:
            messages.warning(request, f"Order {order.order_number} cannot be cancelled as it is already {order.status.lower()}.")
        else:
            order.status = 'Cancelled'
            order.save()
            messages.success(request, f"Order {order.order_number} has been cancelled per SRS §3.4 Protocol.")
            
    return redirect('accounts:dashboard')

def update_profile_view(request):
    if request.method == 'POST' and request.user.is_authenticated:
        full_name = request.POST.get('fullName', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        dob_raw = request.POST.get('dob', '').strip()
        
        if full_name:
            parts = full_name.split()
            request.user.first_name = parts[0]
            request.user.last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
            
        if email:
            request.user.email = email
            
        request.user.save()
        
        if hasattr(request.user, 'profile'):
            if phone:
                request.user.profile.phone_number = phone
            if dob_raw:
                parsed_dob, dob_error = validate_dob(dob_raw)
                if dob_error:
                    messages.error(request, dob_error)
                    return redirect('accounts:dashboard')
                request.user.profile.dob = parsed_dob
            request.user.profile.save()
            
        messages.success(request, "Profile telemetry updated successfully!")
    return redirect('accounts:dashboard')

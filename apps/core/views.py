from django.shortcuts import render, redirect
from django.contrib import messages
from apps.catalog.models import Laptop, Category, Brand, LaptopReview

def home_view(request):
    hero_laptop = Laptop.objects.filter(slug='asus-rog-zephyrus-g16-2024', is_active=True).first()
    if not hero_laptop:
        hero_laptop = Laptop.objects.filter(is_active=True).first()
        
    categories = Category.objects.all()
    brands = Brand.objects.all()
    reviews = LaptopReview.objects.all()[:3]
    
    context = {
        'hero_laptop': hero_laptop,
        'categories': categories,
        'brands': brands,
        'reviews': reviews,
    }
    return render(request, 'core/home.html', context)

def newsletter_subscribe(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if email:
            messages.success(request, f"Telemetry subscription activated for {email}. Transmission initialized.")
        else:
            messages.error(request, "Please enter a valid operator email address.")
    return redirect('core:home')

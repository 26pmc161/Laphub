import os
import uuid
from django import forms
from django.contrib import admin
from django.utils.html import mark_safe
from django.conf import settings
from django.core.files.storage import default_storage
from .models import Brand, Category, Laptop, LaptopImage, LaptopReview

class LaptopImageInline(admin.TabularInline):
    model = LaptopImage
    extra = 2
    fields = ('image_tag', 'image_url', 'caption', 'display_order')
    readonly_fields = ('image_tag',)

    def image_tag(self, obj):
        if obj and obj.image_url:
            return mark_safe(f'<img src="{obj.image_url}" style="width: 50px; height: 38px; object-fit: contain; background: #000; border-radius: 4px;" />')
        return "No Image"
    image_tag.short_description = "Preview"

class LaptopAdminForm(forms.ModelForm):
    upload_main_image = forms.FileField(
        required=False,
        label="Upload Main Image File",
        help_text="Upload an image file from your computer (PNG, JPG, WEBP). Overwrites or updates the Main Image."
    )

    class Meta:
        model = Laptop
        fields = '__all__'

    def save(self, commit=True):
        instance = super().save(commit=False)
        uploaded_file = self.cleaned_data.get('upload_main_image')
        if uploaded_file:
            ext = os.path.splitext(uploaded_file.name)[1].lower() or '.png'
            filename = f"laptops/{uuid.uuid4().hex[:12]}{ext}"
            saved_path = default_storage.save(filename, uploaded_file)
            instance.main_image = settings.MEDIA_URL + saved_path
        if commit:
            instance.save()
            self.save_m2m()
        return instance

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'tier_label')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'badge_text')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Laptop)
class LaptopAdmin(admin.ModelAdmin):
    form = LaptopAdminForm
    list_display = ('image_tag', 'title', 'sku', 'brand', 'category', 'price', 'stock', 'status', 'is_active', 'replaced_by', 'is_featured', 'is_hot_deal')
    list_filter = ('is_active', 'status', 'brand', 'category', 'is_featured', 'is_hot_deal')
    search_fields = ('title', 'sku', 'processor', 'gpu')
    inlines = [LaptopImageInline]
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('current_image_preview', 'replaced_by')

    fieldsets = (
        ("Core Identity", {
            'fields': ('title', 'slug', 'sku', 'brand', 'category')
        }),
        ("Pricing, Stock & Lifecycle Status", {
            'fields': ('price', 'original_price', 'discount_percent', 'stock', 'status', 'is_active', 'replaced_by')
        }),
        ("Product Images", {
            'fields': ('current_image_preview', 'upload_main_image', 'main_image', 'image_thumb1', 'image_thumb2', 'image_thumb3', 'image_thumb4')
        }),
        ("Hardware Specifications", {
            'fields': ('processor', 'gpu', 'ram', 'storage', 'display', 'operating_system', 'chassis_dimensions', 'battery_thermals', 'io_ports')
        }),
        ("Highlights & Ratings", {
            'fields': ('is_featured', 'is_hot_deal', 'rating', 'review_count', 'geekbench_score', 'description')
        }),
    )

    def delete_model(self, request, obj):
        """Soft delete instead of permanently removing product from database."""
        obj.is_active = False
        obj.status = 'Inactive'
        obj.save(update_fields=['is_active', 'status'])

    def delete_queryset(self, request, queryset):
        """Soft delete selected products in bulk."""
        queryset.update(is_active=False, status='Inactive')

    def image_tag(self, obj):
        if obj.main_image:
            return mark_safe(f'<img src="{obj.main_image}" style="width: 45px; height: 35px; object-fit: contain; background: #000; border-radius: 4px;" />')
        return "No Image"
    image_tag.short_description = "Image"

    def current_image_preview(self, obj):
        if obj and obj.main_image:
            return mark_safe(f'<div style="margin-bottom: 8px;"><img src="{obj.main_image}" style="max-height: 180px; max-width: 280px; object-fit: contain; background: #0f172a; padding: 6px; border-radius: 8px; border: 1px solid #334155;" /><br><span style="color:#64748b; font-size:12px;">Current image source: {obj.main_image}</span></div>')
        return "No image uploaded or set yet."
    current_image_preview.short_description = "Current Image Preview"

@admin.register(LaptopImage)
class LaptopImageAdmin(admin.ModelAdmin):
    list_display = ('image_tag', 'laptop', 'image_url', 'caption', 'display_order', 'created_at')
    list_filter = ('laptop__brand',)
    search_fields = ('laptop__title', 'laptop__sku', 'caption', 'image_url')

    def image_tag(self, obj):
        if obj.image_url:
            return mark_safe(f'<img src="{obj.image_url}" style="width: 45px; height: 35px; object-fit: contain; background: #000; border-radius: 4px;" />')
        return "No Image"
    image_tag.short_description = "Preview"

@admin.register(LaptopReview)
class LaptopReviewAdmin(admin.ModelAdmin):
    list_display = ('laptop', 'author_name', 'user', 'role_title', 'rating', 'is_verified_purchaser', 'created_at')
    list_filter = ('rating', 'is_verified_purchaser', 'created_at')
    search_fields = ('author_name', 'comment', 'laptop__title', 'laptop__sku', 'user__username', 'user__email')

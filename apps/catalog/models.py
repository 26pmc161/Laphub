from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User

class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    tier_label = models.CharField(max_length=100, default='Silicon Partner')
    icon_name = models.CharField(max_length=50, default='memory')
    description = models.TextField(blank=True, default='')
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or 'brand'
        base_slug = self.slug
        counter = 1
        while Brand.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            self.slug = f"{base_slug}-{counter}"
            counter += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    badge_text = models.CharField(max_length=100, default='CURATED CLUSTER')
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = 'Categories'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or 'category'
        base_slug = self.slug
        counter = 1
        while Category.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            self.slug = f"{base_slug}-{counter}"
            counter += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Laptop(models.Model):
    STATUS_CHOICES = (
        ('In Stock', 'In Stock'),
        ('Out of Stock', 'Out of Stock'),
        ('Inactive', 'Inactive'),
    )

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    sku = models.CharField(max_length=100, db_index=True)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='laptops')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='laptops')
    
    price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    discount_percent = models.IntegerField(default=0)
    stock = models.PositiveIntegerField(default=10)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='In Stock', db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    replaced_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replaced_products'
    )
    
    # Flags
    is_featured = models.BooleanField(default=False)
    is_hot_deal = models.BooleanField(default=False)
    
    # Specs
    processor = models.CharField(max_length=200)
    gpu = models.CharField(max_length=200)
    ram = models.CharField(max_length=100)
    storage = models.CharField(max_length=100)
    display = models.CharField(max_length=255)
    operating_system = models.CharField(max_length=100, default='Windows 11 Pro 64-bit')
    chassis_dimensions = models.CharField(max_length=255, default='35.4 x 24.6 x 1.49 cm, 1.85 kg')
    battery_thermals = models.CharField(max_length=255, default='90WHrs 4-cell Li-ion, 240W GaN AC Power Adapter')
    io_ports = models.TextField(default='Thunderbolt 4, USB 3.2 Gen 2 Type-C, HDMI 2.1, SD Express 7.0, 3.5mm combo')
    
    # Images (High-res URLs from design specs)
    main_image = models.URLField(max_length=1000)
    image_thumb1 = models.URLField(max_length=1000, blank=True, null=True)
    image_thumb2 = models.URLField(max_length=1000, blank=True, null=True)
    image_thumb3 = models.URLField(max_length=1000, blank=True, null=True)
    image_thumb4 = models.URLField(max_length=1000, blank=True, null=True)
    
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.9)
    review_count = models.PositiveIntegerField(default=120)
    geekbench_score = models.CharField(max_length=50, default='21,490 pts')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['sku'],
                condition=models.Q(is_active=True),
                name='unique_active_laptop_sku'
            )
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title) or 'laptop'
        base_slug = self.slug
        counter = 1
        while Laptop.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            self.slug = f"{base_slug}-{counter}"
            counter += 1

        # Keep is_active and status synchronized
        if self.status == 'Inactive' or not self.is_active:
            self.is_active = False
            self.status = 'Inactive'
        elif self.stock <= 0:
            self.status = 'Out of Stock'
        else:
            self.status = 'In Stock'

        super().save(*args, **kwargs)

    @property
    def is_available_for_purchase(self):
        return (
            self.is_active
            and self.status not in ('Inactive', 'Out of Stock')
            and self.stock > 0
        )

    @property
    def is_in_stock(self):
        return self.is_available_for_purchase

    @property
    def stock_status_label(self):
        if not self.is_active or self.status == 'Inactive':
            return 'Inactive'
        if self.stock <= 0 or self.status == 'Out of Stock':
            return 'Out of Stock'
        elif self.stock < 5:
            return 'Low Stock'
        return 'In Stock'

    @property
    def all_images(self):
        """
        Returns an ordered list of unique image dictionaries:
        [{'url': ..., 'label': ...}, ...]
        """
        imgs = []
        seen = set()
        if self.main_image and self.main_image not in seen:
            imgs.append({'url': self.main_image, 'label': 'Main Perspective'})
            seen.add(self.main_image)

        slots = [
            (self.image_thumb1, 'I/O Ports & Connectivity'),
            (self.image_thumb2, 'Keyboard Deck & Trackpad'),
            (self.image_thumb3, 'Vapor Chamber & Thermals'),
            (self.image_thumb4, 'Chassis Profile')
        ]
        for thumb_url, default_label in slots:
            if thumb_url and thumb_url not in seen:
                imgs.append({'url': thumb_url, 'label': default_label})
                seen.add(thumb_url)

        for gi in self.gallery_images.all():
            if gi.image_url and gi.image_url not in seen:
                imgs.append({'url': gi.image_url, 'label': gi.caption or f'Gallery Angle #{gi.id}'})
                seen.add(gi.image_url)

        return imgs

    def __str__(self):
        return f"{self.title} ({self.sku})"

class LaptopImage(models.Model):
    laptop = models.ForeignKey(Laptop, on_delete=models.CASCADE, related_name='gallery_images')
    image_url = models.CharField(max_length=1000)
    caption = models.CharField(max_length=150, blank=True, default='')
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Laptop Gallery Image'
        verbose_name_plural = 'Laptop Gallery Images'

    def __str__(self):
        return f"{self.laptop.title} - Image #{self.id}"

class LaptopReview(models.Model):
    laptop = models.ForeignKey(Laptop, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='laptop_reviews')
    author_name = models.CharField(max_length=150)
    role_title = models.CharField(max_length=150, default='Verified Architect')
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField()
    is_verified_purchaser = models.BooleanField(default=True)
    helpful_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.author_name} ({self.rating}★) for {self.laptop.title}"

# Alias Product to Laptop to represent the product entity across the stack
Product = Laptop

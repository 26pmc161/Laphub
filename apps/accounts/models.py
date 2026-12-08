from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=50, blank=True, default='+1 (555) 019-8234')
    dob = models.DateField(null=True, blank=True, verbose_name='Date of Birth')
    avatar_url = models.URLField(
        max_length=1000, 
        blank=True, 
        default='https://lh3.googleusercontent.com/aida-public/AB6AXuDVo3uksVHHvMugwe5qInjcAc_GD35xQ0KTQIqBXDkuD8P32o8mXC5SETZgvBLLdZoW5IujkP0AJalzM5FlONj2raRnc7qoe2FNNKN0gz8Equ91tF1WaaP8UvSV90oaI2kvVYRS7b7qtKTTQ7nO9tsc7ujTgUPozHiroA3D1jsEAEmrf06hF2ZrmlpKA2CMa_og9THTZuTmQepu6HFNnOOSTCzXYaCzgaiv_P9eccpaZY6Rt4Bx-JTkKA'
    )
    
    # Saved Address
    street_address = models.CharField(max_length=255, default='4820 Pike Street, Suite #14B')
    suite = models.CharField(max_length=100, default='Suite #14B')
    city = models.CharField(max_length=100, default='Seattle')
    state = models.CharField(max_length=50, default='WA')
    zip_code = models.CharField(max_length=20, default='98101')
    country = models.CharField(max_length=100, default='United States')
    gate_code = models.CharField(max_length=50, default='#8921')

    def __str__(self):
        return f"{self.user.username} Profile"

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()

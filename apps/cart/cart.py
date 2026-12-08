from decimal import Decimal
from django.conf import settings
from django.db import transaction
from apps.catalog.models import Laptop
from apps.cart.models import Cart as CartModel, CartItem

class Cart:
    def __init__(self, request):
        self.session = request.session
        self.user = getattr(request, 'user', None)
        self.is_authenticated = bool(self.user and self.user.is_authenticated)
        self.db_cart = None
        
        if self.is_authenticated:
            self.session_key = f"{settings.CART_SESSION_ID}_{self.user.id}"
            self.db_cart = (
                CartModel.objects.filter(user=self.user, is_active=True)
                .prefetch_related('items')
                .order_by('-updated_at')
                .first()
            )
            if self.db_cart is not None:
                cart = {
                    str(item.laptop_id): {
                        'quantity': int(item.quantity),
                        'price': str(item.price),
                        'specs': item.specs or '',
                    }
                    for item in self.db_cart.items.all()
                }
                self.session[self.session_key] = cart
            else:
                cart = self.session.get(self.session_key)
                if not cart:
                    cart = self.session[self.session_key] = {}
                elif cart:
                    self.cart = cart
                    self._sync_to_db()
            self.cart = cart
        else:
            self.session_key = settings.CART_SESSION_ID
            self.cart = {}

    def _sync_to_db(self):
        if not self.is_authenticated:
            return
        with transaction.atomic():
            if self.db_cart is None:
                if not self.cart:
                    return
                self.db_cart = CartModel.objects.create(
                    user=self.user,
                    session_key=self.session.session_key or '',
                    is_active=True,
                )

            laptop_ids = [int(lid) for lid in self.cart.keys() if str(lid).isdigit()]
            existing_laptops = set(
                Laptop.objects.filter(id__in=laptop_ids).values_list('id', flat=True)
            )
            valid_ids = []
            for lid_str, item_data in self.cart.items():
                if not str(lid_str).isdigit():
                    continue
                lid = int(lid_str)
                if lid not in existing_laptops:
                    continue
                valid_ids.append(lid)
                CartItem.objects.update_or_create(
                    cart=self.db_cart,
                    laptop_id=lid,
                    defaults={
                        'quantity': int(item_data['quantity']),
                        'price': Decimal(str(item_data['price'])),
                        'specs': (item_data.get('specs') or '')[:255],
                    },
                )
            CartItem.objects.filter(cart=self.db_cart).exclude(laptop_id__in=valid_ids).delete()

    def add(self, laptop, quantity=1, override_quantity=False, specs=''):
        if not self.is_authenticated:
            return False
        if not laptop or not laptop.is_available_for_purchase:
            return False
        qty = int(quantity)
        if qty <= 0:
            return False
        laptop_id = str(laptop.id)
        current_qty = int(self.cart[laptop_id]['quantity']) if laptop_id in self.cart else 0
        target_qty = qty if override_quantity else current_qty + qty
        if target_qty > laptop.stock:
            return False

        if laptop_id not in self.cart:
            self.cart[laptop_id] = {
                'quantity': 0,
                'price': str(laptop.price),
                'specs': specs or f"{laptop.processor} • {laptop.gpu}"
            }
        self.cart[laptop_id]['quantity'] = target_qty
            
        if specs:
            self.cart[laptop_id]['specs'] = specs
            
        self.save()
        return True

    def get_unavailable_items(self):
        """
        Validate all items currently stored in the session cart against live DB state.
        Returns a list of dicts describing any inactive, out-of-stock, or over-requested items.
        """
        laptop_ids = list(self.cart.keys())
        if not laptop_ids:
            return []
        laptops = {str(lap.id): lap for lap in Laptop.objects.filter(id__in=laptop_ids)}
        unavailable = []
        for lid, item_data in self.cart.items():
            laptop = laptops.get(lid)
            qty = int(item_data.get('quantity', 0))
            if not laptop:
                unavailable.append({
                    'laptop_id': lid,
                    'laptop': None,
                    'title': 'Unavailable Product',
                    'reason': 'Product no longer exists.'
                })
            elif not laptop.is_active or laptop.status == 'Inactive':
                unavailable.append({
                    'laptop_id': lid,
                    'laptop': laptop,
                    'title': laptop.title,
                    'reason': f"{laptop.title} is no longer active or has been replaced."
                })
            elif laptop.stock <= 0 or laptop.status == 'Out of Stock':
                unavailable.append({
                    'laptop_id': lid,
                    'laptop': laptop,
                    'title': laptop.title,
                    'reason': f"{laptop.title} is currently out of stock."
                })
            elif qty > laptop.stock:
                unavailable.append({
                    'laptop_id': lid,
                    'laptop': laptop,
                    'title': laptop.title,
                    'reason': f"Only {laptop.stock} unit(s) of {laptop.title} available in stock."
                })
        return unavailable

    def update(self, laptop_id, quantity):
        if not self.is_authenticated:
            return False
        laptop_id = str(laptop_id)
        if laptop_id in self.cart:
            qty = int(quantity)
            if qty > 0:
                self.cart[laptop_id]['quantity'] = qty
            else:
                del self.cart[laptop_id]
            self.save()
            return True
        return False

    def remove(self, laptop_id):
        if not self.is_authenticated:
            return False
        laptop_id = str(laptop_id)
        if laptop_id in self.cart:
            del self.cart[laptop_id]
            self.save()
            return True
        return False

    def save(self):
        if self.is_authenticated:
            self.session[self.session_key] = self.cart
            self.session.modified = True
            self._sync_to_db()

    def clear(self):
        if self.session_key in self.session:
            del self.session[self.session_key]
        self.cart = {}
        if self.is_authenticated:
            self.session.modified = True
            if self.db_cart is not None:
                CartItem.objects.filter(cart=self.db_cart).delete()

    def __iter__(self):
        laptop_ids = list(self.cart.keys())
        laptops = Laptop.objects.filter(id__in=laptop_ids)
        laptop_map = {str(lap.id): lap for lap in laptops}

        for laptop_id, item_data in self.cart.items():
            if laptop_id in laptop_map:
                price = Decimal(str(item_data['price']))
                qty = int(item_data['quantity'])
                yield {
                    'laptop': laptop_map[laptop_id],
                    'quantity': qty,
                    'price': price,
                    'total_price': price * qty,
                    'specs': item_data.get('specs', '')
                }

    def __len__(self):
        return sum(int(item['quantity']) for item in self.cart.values())

    def get_subtotal(self):
        return sum(Decimal(str(item['price'])) * int(item['quantity']) for item in self.cart.values())

    def get_tax(self):
        return round(self.get_subtotal() * Decimal('0.07'), 2)

    def get_total_price(self, shipping_fee=0):
        return self.get_subtotal() + self.get_tax() + Decimal(str(shipping_fee))

from apps.catalog.models import Laptop

WISHLIST_SESSION_ID = 'laphub_wishlist'

class Wishlist:
    def __init__(self, request):
        self.session = request.session
        self.user = getattr(request, 'user', None)
        self.is_authenticated = bool(self.user and self.user.is_authenticated)

        if self.is_authenticated:
            self.session_key = f"{WISHLIST_SESSION_ID}_{self.user.id}"
            wishlist = self.session.get(self.session_key)
            if wishlist is None or not isinstance(wishlist, list):
                wishlist = []
                self.session[self.session_key] = wishlist
            self.wishlist = [int(x) for x in wishlist if str(x).isdigit()]
        else:
            self.session_key = WISHLIST_SESSION_ID
            self.wishlist = []

    def add(self, laptop_id):
        if not self.is_authenticated:
            return False
        laptop_id = int(laptop_id)
        laptop = Laptop.objects.filter(id=laptop_id).first()
        if not laptop or not laptop.is_available_for_purchase:
            return False
        if laptop_id not in self.wishlist:
            self.wishlist.append(laptop_id)
            self.save()
            return True
        return False

    def remove(self, laptop_id):
        if not self.is_authenticated:
            return False
        laptop_id = int(laptop_id)
        if laptop_id in self.wishlist:
            self.wishlist.remove(laptop_id)
            self.save()
            return True
        return False

    def toggle(self, laptop_id):
        if not self.is_authenticated:
            return 'unauthenticated'
        laptop_id = int(laptop_id)
        if laptop_id in self.wishlist:
            self.wishlist.remove(laptop_id)
            action = 'removed'
        else:
            self.wishlist.append(laptop_id)
            action = 'added'
        self.save()
        return action

    def clear(self):
        self.wishlist = []
        if self.session_key in self.session:
            del self.session[self.session_key]
        if self.is_authenticated:
            self.save()

    def save(self):
        if self.is_authenticated:
            self.session[self.session_key] = list(self.wishlist)
            self.session.modified = True

    def get_active_ids(self):
        if not self.wishlist:
            return []
        active_set = set(
            Laptop.objects.filter(id__in=self.wishlist, is_active=True).values_list('id', flat=True)
        )
        return [lid for lid in self.wishlist if lid in active_set]

    def __len__(self):
        return len(self.get_active_ids())

    def __contains__(self, laptop_id):
        return int(laptop_id) in self.wishlist

    def get_items(self):
        if not self.wishlist:
            return Laptop.objects.none()
        # Preserve insertion order; exclude soft-deleted / inactive products
        items = list(Laptop.objects.filter(id__in=self.wishlist, is_active=True).select_related('brand', 'category'))
        item_map = {item.id: item for item in items}
        ordered = [item_map[lid] for lid in self.wishlist if lid in item_map]
        return ordered

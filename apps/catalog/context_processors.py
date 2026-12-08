from .wishlist import Wishlist

def wishlist(request):
    w = Wishlist(request)
    if not (request.user and request.user.is_authenticated):
        return {
            'wishlist': w,
            'wishlist_count': 0,
            'wishlist_laptop_ids': set(),
        }
    active_ids = w.get_active_ids()
    return {
        'wishlist': w,
        'wishlist_count': len(active_ids),
        'wishlist_laptop_ids': set(active_ids),
    }

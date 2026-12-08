from decimal import Decimal
from .cart import Cart

def cart(request):
    c = Cart(request)
    if not (request.user and request.user.is_authenticated):
        return {
            'cart': c,
            'cart_count': 0,
            'cart_subtotal': Decimal('0.00'),
            'cart_total': Decimal('0.00'),
        }
    return {
        'cart': c,
        'cart_count': len(c),
        'cart_subtotal': c.get_subtotal(),
        'cart_total': c.get_total_price(),
    }

from .funcs import get_cart
from django.db.models import Q, Sum
from django.http import HttpRequest


def default(request: HttpRequest):
    cart = get_cart(request)
    cart_items = cart.items.all()
    cart_items_count = cart_items.aggregate(total=Sum('quantity'))['total'] or 0

    # Create a dict: {product_id: quantity}
    cart_items_ids = {
        item.product_id: item.quantity
        for item in cart_items
    }

    # print(60 in cart_items_ids, cart_items_ids)
    return {
        "cart_items": cart_items,
        "cart_items_ids": cart_items_ids,
        "cart_items_count": cart_items_count,
    }

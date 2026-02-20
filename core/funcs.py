from .models import Cart
from django.http import HttpRequest

def get_cart(request:HttpRequest):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        
        cart, created = Cart.objects.get_or_create(session_id=session_key, user=None)
    
    return cart
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.http import JsonResponse, HttpRequest
from django.views.decorators.http import require_POST, require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import timedelta
import json


from .funcs import get_cart

# Create your views here.
from .models import (
    User, Category, Product, Order, OrderItem,
    Cart, CartItem, OTP
)
from .forms import (
    CustomUserCreationForm, GuestOrderForm,
    OTPVerificationForm, CheckoutForm
)
from .utils import generate_otp, send_sms_otp, send_whatsapp_otp
from .otp_service import TwilioService, WhatsAppService


def home(request: HttpRequest):
    categories = Category.objects.all()[:6]
    featured_products = Product.objects.filter(is_available=True)[:8]

    context = {
        'categories': categories,
        'featured_products': featured_products,
    }
    return render(request, 'index.html', context)


def menu(request: HttpRequest):
    categories = Category.objects.all().prefetch_related('products')
    category_filter = request.GET.get('category')

    if category_filter:
        products = Product.objects.filter(
            category__slug=category_filter,
            is_available=True
        )
    else:
        products = Product.objects.filter(is_available=True)

    context = {
        'categories': categories,
        'products': products,
        'selected_category': category_filter,
    }
    return render(request, 'menu.html', context)


def product_detail(request: HttpRequest, product_id):
    product = get_object_or_404(Product, id=product_id)
    related_products = Product.objects.filter(
        category=product.category,
        is_available=True
    ).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'product_detail.html', context)


def about_view(request):
    """About page view"""
    context = {
        'page_title': 'About Us',
        'active_page': 'about'
    }
    return render(request, 'about.html', context)


def contact_view(request):
    """Contact page view"""
    if request.method == 'POST':
        # Handle contact form submission
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        newsletter = request.POST.get('newsletter') == 'on'

        # Save contact message to database
        from .models import ContactMessage
        contact_message = ContactMessage.objects.create(
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message,
            newsletter_subscription=newsletter
        )

        messages.success(
            request, 'Thank you for your message! We will get back to you soon.')
        return redirect('contact')

    context = {
        'page_title': 'Contact Us',
        'active_page': 'contact'
    }
    return render(request, 'contact.html', context)


def register_view(request: HttpRequest):
    if request.method == 'POST':
        # register logic here
        pass
    form = CustomUserCreationForm()
    context = {'form': form}
    return render(request, 'auth/register.html', context)


def guest_order_view(request: HttpRequest):
    if request.method == 'POST':
        form = GuestOrderForm(request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data['phone_number']
            email = form.cleaned_data.get('email', '')

            # Generate and send OTP
            otp_code = generate_otp()
            otp = OTP.objects.create(
                phone_number=phone_number,
                otp_code=otp_code,
                expires_at=timezone.now() + timedelta(minutes=10)
            )

            # Send OTP via SMS and WhatsApp
            try:
                send_sms_otp(phone_number, otp_code)
                send_whatsapp_otp(phone_number, otp_code)
                messages.success(request, 'OTP sent to your phone number.')
            except Exception as e:
                messages.error(request, f'Error sending OTP: {str(e)}')

            request.session['guest_phone_number'] = phone_number
            request.session['guest_email'] = email
            return redirect('verify_otp')
    else:
        form = GuestOrderForm()

    context = {'form': form, 'is_guest': True}
    return render(request, 'auth/register.html', context)


def verify_otp_view(request: HttpRequest):
    phone_number = (request.session.get('pending_phone_number')
                    or request.session.get('guest_phone_number'))

    if not phone_number:
        return redirect('home')

    if request.method == 'POST':
        # otp verify logic here
        messages.success(
            request, 'Account verified successfully!')

        return redirect('home')
    else:
        form = OTPVerificationForm()

    context = {'form': form, 'phone_number': phone_number}
    return render(request, 'auth/otp_verify.html', context)


@login_required
def profile_view(request: HttpRequest):
    orders = Order.objects.filter(
        user=request.user).order_by('-created_at')[:10]
    context = {'orders': orders}
    return render(request, 'user/profile.html', context)


@login_required
def order_history(request: HttpRequest):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {'orders': page_obj}
    return render(request, 'user/orders.html', context)


@login_required
def order_detail(request: HttpRequest, order_number):
    order = get_object_or_404(
        Order, order_number=order_number, user=request.user)
    context = {'order': order}
    return render(request, 'user/order_detail.html', context)


def cart_view(request: HttpRequest):
    cart = get_cart(request)
    cart_items = cart.items.all() if cart else []

    subtotal = sum(float(item.product.price) * float(item.quantity)
                   for item in cart_items)
    tax = subtotal * 0.08  # 8% tax
    total = subtotal + tax

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'tax': tax,
        'total': total,
    }
    return render(request, 'cart.html', context)


def checkout_view(request: HttpRequest):
    cart = get_cart(request)
    if not cart or not cart.items.exists():
        return redirect('cart')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Create order
            cart_items = cart.items.all()
            subtotal = sum(item.product.price *
                           item.quantity for item in cart_items)
            tax = subtotal * 0.08
            total = subtotal + tax

            if request.user.is_authenticated:
                user = request.user
                phone_number = user.phone_number
                email = user.email
                is_guest = False
            else:
                guest_info = request.session.get('verified_guest')
                if not guest_info:
                    messages.error(
                        request, 'Please verify your phone number first.')
                    return redirect('guest_order')

                user = None
                phone_number = guest_info['phone_number']
                email = guest_info.get('email', '')
                is_guest = True

            order = Order.objects.create(
                user=user,
                phone_number=phone_number,
                email=email,
                is_guest=is_guest,
                payment_method=form.cleaned_data['payment_method'],
                subtotal=subtotal,
                tax=tax,
                total=total,
                special_instructions=form.cleaned_data['special_instructions'],
                estimated_pickup_time=timezone.now() + timedelta(minutes=30)
            )

            # Create order items
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )

            # Clear cart
            cart.items.all().delete()
            cart.delete()

            # Send confirmation
            try:
                send_order_confirmation(phone_number, order)
            except Exception as e:
                print(f"Error sending confirmation: {e}")

            messages.success(
                request, f'Order placed successfully! Order #: {order.order_number}')
            return redirect('order_confirmation', order_number=order.order_number)
    else:
        form = CheckoutForm()

    cart_items = cart.items.all()
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    tax = subtotal * 0.08
    total = subtotal + tax

    context = {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'tax': tax,
        'total': total,
    }
    return render(request, 'checkout.html', context)


def order_confirmation(request: HttpRequest, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    context = {'order': order}
    return render(request, 'order_confirmation.html', context)


@require_POST
@csrf_exempt
def add_to_cart(request: HttpRequest):
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        quantity = int(data.get('quantity', 1))

        product = get_object_or_404(Product, id=product_id, is_available=True)
        cart = get_cart(request)

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        item_name = cart_item.product.name

        cart_items_count = cart.items.aggregate(
            total=Sum('quantity'))['total'] or 0

        return JsonResponse({
            'success': True,
            'item_name': item_name,
            'message': f'Item: {item_name} added to cart',
            'item_id': cart_item.id,
            'cart_items_count': cart_items_count,
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        })


@require_POST
@csrf_exempt
def update_cart_item(request: HttpRequest):
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        quantity = int(data.get('quantity', 1))
        cart = get_cart(request)

        query = (Q(id=item_id) | Q(product__id=item_id)) & Q(cart=cart)

        cart_item = get_object_or_404(CartItem, query)

        if quantity <= 0:
            cart_item.delete()
            removed = True
        else:
            cart_item.quantity = quantity
            cart_item.save()
            removed = False

        cart_items_count = cart.items.aggregate(
            total=Sum('quantity'))['total'] or 0

        return JsonResponse({
            'success': True,
            'removed': removed,
            'item_id': item_id,
            'cart_items_count': cart_items_count,
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        })


@require_http_methods(['DELETE'])
@csrf_exempt
def remove_from_cart(request: HttpRequest):
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        cart = get_cart(request)

        query = (Q(id=item_id) | Q(product__id=item_id)) & Q(cart=cart)

        cart_item = get_object_or_404(CartItem, query)
        item_name = cart_item.product.name
        cart_item.delete()

        cart_items_count = cart.items.aggregate(
            total=Sum('quantity'))['total'] or 0

        return JsonResponse({
            'success': True,
            'item_name': item_name,
            'message': f'Item: {item_name} removed from cart',
            'item_id': item_id,
            'cart_items_count': cart_items_count,
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        })


@require_http_methods(['POST', 'DELETE'])
@csrf_exempt
def clear_cart(request: HttpRequest):
    """Clear entire cart from database"""
    try:
        cart = get_cart(request)
        if cart:
            cart_items_count = cart.items.aggregate(
                total=Sum('quantity'))['total'] or 0
            cart.delete()
            # Also clear session cart
            if 'cart' in request.session:
                del request.session['cart']
            message = f'Cart cleared ({cart_items_count} items removed)'
        else:
            message = 'Cart is already empty'

        return JsonResponse({
            'success': True,
            'message': message,
            'cart_items_count': 0,
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        })


def send_order_confirmation(phone_number, order):
    message = f"""
    🍔 Order Confirmation 🍟
    
    Order #: {order.order_number}
    Status: {order.get_status_display()}
    Total: R{order.total}
    
    Estimated Pickup: {order.estimated_pickup_time.strftime('%I:%M %p')}
    
    Thank you for your order!
    """

    try:
        send_sms_otp(phone_number, message)
    except Exception as e:
        print(f"Error sending SMS confirmation: {e}")

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .api_views import (
    ProductViewSet, CategoryViewSet,
    OrderViewSet, CartAPIView,
    OTPAPIView, OrderTrackingAPIView
)

router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'orders', OrderViewSet, basename='Order')

urlpatterns = [
    # Website URLs
    path('', views.home, name='home'),
    path('menu/', views.menu, name='menu'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('order-confirmation/<uuid:order_number>/', views.order_confirmation, name='order_confirmation'),
    
    # Authentication URLs
    path('register/', views.register_view, name='register'),
    path('guest-order/', views.guest_order_view, name='guest_order'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('contact/submit/', views.contact_view, name='contact_submit'),  # For AJAX submissions

    # User URLs
    path('profile/', views.profile_view, name='profile'),
    path('orders/', views.order_history, name='order_history'),
    path('orders/<uuid:order_number>/', views.order_detail, name='order_detail'),
    
    # Cart AJAX URLs
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('update-cart-item/', views.update_cart_item, name='update_cart_item'),
    path('remove-from-cart/', views.remove_from_cart, name='remove_from_cart'),
    path('clear-cart/', views.clear_cart, name='clear_cart'),
    
    # API URLs
    path('api/', include(router.urls)),
    path('api/cart/sync/', CartAPIView.as_view(), name='cart_sync'),
    path('api/otp/', OTPAPIView.as_view(), name='otp_api'),
    path('api/track-order/<uuid:order_number>/', OrderTrackingAPIView.as_view(), name='track_order_api'),
]
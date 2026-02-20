from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta
import json

from .models import Product, Order, OrderItem, Category
from .serializers import (
    ProductSerializer, CategorySerializer,
    OrderSerializer, OrderItemSerializer
)

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.filter(is_available=True)
    serializer_class = ProductSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category__slug=category)
        return queryset

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return Order.objects.all()
        return Order.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get('status')
        
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            
            # Send notification
            self.send_status_notification(order)
            
            return Response({'status': 'updated'})
        return Response({'error': 'Invalid status'}, status=400)
    
    def send_status_notification(self, order):
        # Send SMS/WhatsApp notification about status change
        pass

class CartAPIView(APIView):
    def post(self, request):
        # Sync cart with server
        cart_data = request.data.get('items', [])
        request.session['cart'] = cart_data
        return Response({'status': 'synced'})

class OTPAPIView(APIView):
    def post(self, request):
        phone_number = request.data.get('phone_number')
        action_type = request.data.get('action')  # 'send' or 'verify'
        
        if action_type == 'send':
            # Generate and send OTP
            from .utils import generate_otp, send_sms_otp, send_whatsapp_otp
            
            otp_code = generate_otp()
            
            # Store OTP in database
            from .models import OTP
            otp = OTP.objects.create(
                phone_number=phone_number,
                otp_code=otp_code,
                expires_at=timezone.now() + timedelta(minutes=10)
            )
            
            # Send OTP
            try:
                send_sms_otp(phone_number, otp_code)
                send_whatsapp_otp(phone_number, otp_code)
                return Response({'success': True, 'message': 'OTP sent'})
            except Exception as e:
                return Response({'success': False, 'message': str(e)})
        
        elif action_type == 'verify':
            otp_code = request.data.get('otp_code')
            
            # Verify OTP
            from .models import OTP
            try:
                otp = OTP.objects.get(
                    phone_number=phone_number,
                    otp_code=otp_code,
                    is_used=False
                )
                
                if otp.is_valid():
                    otp.is_used = True
                    otp.save()
                    return Response({'success': True, 'message': 'OTP verified'})
                else:
                    return Response({'success': False, 'message': 'OTP expired'})
            except OTP.DoesNotExist:
                return Response({'success': False, 'message': 'Invalid OTP'})
        
        return Response({'success': False, 'message': 'Invalid action'})

class OrderTrackingAPIView(APIView):
    def get(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number)
        
        # Check permission
        if not (request.user.is_staff or order.user == request.user or 
                request.session.get('guest_order_number') == order_number):
            return Response({'error': 'Not authorized'}, status=403)
        
        serializer = OrderSerializer(order)
        return Response(serializer.data)
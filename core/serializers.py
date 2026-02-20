from rest_framework import serializers
from .models import Product, Category, Order, OrderItem

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image']

class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True
    )
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'category', 'category_id',
            'description', 'ingredients', 'calories',
            'size', 'price', 'is_available', 'image',
            'preparation_time'
        ]

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_available=True),
        source='product',
        write_only=True
    )
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_id', 'quantity', 'price']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'user', 'phone_number', 'email',
            'is_guest', 'status', 'status_display', 'payment_method',
            'payment_method_display', 'payment_status', 'subtotal',
            'tax', 'total', 'special_instructions', 'estimated_pickup_time',
            'created_at', 'updated_at', 'items'
        ]
        read_only_fields = [
            'order_number', 'subtotal', 'tax', 'total',
            'created_at', 'updated_at'
        ]
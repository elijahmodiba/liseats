from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import (
    Category, Product, Order,
    OrderItem, Cart, CartItem, OTP, ContactMessage
)

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")

# Register your models here.


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # Display fields in list view
    list_display = ('email', 'phone_number', 'is_verified',
                    'is_active', 'date_joined')

    list_filter = ('is_verified', 'is_active', 'is_staff', 'is_superuser')
    search_fields = ('email', 'phone_number')
    ordering = ('-date_joined',)

    # Customize the add user form
    add_form = CustomUserCreationForm
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'phone_number', 'password1', 'password2'),
        }),
    )

    # Fields shown when editing an existing user
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ("Personal info", {"fields": ("first_name", "last_name", "email", 'phone_number')}),
        ('Permissions',
         {
             'fields': (
                 'is_verified', 'is_active',
                 'is_staff', 'is_superuser',
                 'groups', 'user_permissions'
             )
         }
         ),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
# admin.site.register(User, UserAdmin)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject_display', 'is_read', 'created_at')
    list_filter = ('subject', 'is_read', 'newsletter_subscription', 'created_at')
    search_fields = ('name', 'email', 'message')
    list_editable = ('is_read',)
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Contact Information', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Message Details', {
            'fields': ('subject', 'message', 'newsletter_subscription')
        }),
        ('Status', {
            'fields': ('is_read',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def subject_display(self, obj):
        return obj.get_subject_display()
    subject_display.short_description = 'Subject'
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
        self.message_user(request, "Selected messages marked as read.")
    mark_as_read.short_description = "Mark selected messages as read"
    
    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
        self.message_user(request, "Selected messages marked as unread.")
    mark_as_unread.short_description = "Mark selected messages as unread"

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'display_order')
    list_editable = ('display_order',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'size', 'price', 'is_available')
    list_filter = ('category', 'size', 'is_available')
    list_editable = ('price', 'is_available')
    search_fields = ('name', 'description')

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'category', 'description', 'ingredients', 'calories')
        }),
        ('Pricing & Availability', {
            'fields': ('size', 'price', 'is_available', 'preparation_time')
        }),
        ('Media', {
            'fields': ('image',)
        }),
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price')
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'phone_number',
                    'status', 'total', 'created_at')
    list_filter = ('status', 'payment_method', 'payment_status', 'created_at')
    search_fields = ('order_number', 'phone_number', 'email')
    readonly_fields = ('order_number', 'subtotal', 'tax',
                       'total', 'created_at', 'updated_at')
    inlines = [OrderItemInline]

    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'user', 'phone_number', 'email', 'is_guest')
        }),
        ('Order Details', {
            'fields': ('status', 'payment_method', 'payment_status')
        }),
        ('Financial', {
            'fields': ('subtotal', 'tax', 'total')
        }),
        ('Additional Information', {
            'fields': ('special_instructions', 'estimated_pickup_time')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    actions = ['mark_as_preparing', 'mark_as_ready', 'mark_as_picked_up']

    def mark_as_preparing(self, request, queryset):
        queryset.update(status='preparing')
        self.message_user(request, "Selected orders marked as preparing.")
    mark_as_preparing.short_description = "Mark selected orders as preparing"

    def mark_as_ready(self, request, queryset):
        queryset.update(status='ready')
        self.message_user(
            request, "Selected orders marked as ready for pickup.")
    mark_as_ready.short_description = "Mark selected orders as ready for pickup"

    def mark_as_picked_up(self, request, queryset):
        queryset.update(status='picked_up')
        self.message_user(request, "Selected orders marked as picked up.")
    mark_as_picked_up.short_description = "Mark selected orders as picked up"


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'session_id', 'items_count', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('session_id', 'user__email')

    def items_count(self, obj):
        return obj.items.count()
    items_count.short_description = 'Items'


@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'otp_code',
                    'is_used', 'created_at', 'expires_at')
    list_filter = ('is_used', 'created_at')
    search_fields = ('phone_number', 'otp_code')
    readonly_fields = ('created_at',)

# Unregister default groups if needed
# admin.site.unregister(Group)

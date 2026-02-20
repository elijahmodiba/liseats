from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Order, Product

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15, required=True)
    
    class Meta:
        model = User
        fields = ('email', 'phone_number', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data['phone_number']
        if commit:
            user.save()
        return user

class GuestOrderForm(forms.Form):
    phone_number = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': '+1234567890',
            'class': 'form-control'
        })
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={
            'placeholder': 'email@example.com',
            'class': 'form-control'
        })
    )

class OTPVerificationForm(forms.Form):
    otp_code = forms.CharField(
        max_length=6,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter 6-digit OTP',
            'class': 'form-control',
            'maxlength': '6'
        })
    )

class CheckoutForm(forms.ModelForm):
    PAYMENT_METHODS = [
        ('cash', 'Cash on Pickup'),
        ('card', 'Credit/Debit Card'),
        ('online', 'Online Payment'),
    ]
    
    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHODS,
        widget=forms.RadioSelect
    )
    special_instructions = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 3,
            'placeholder': 'Any special instructions for your order...',
            'class': 'form-control'
        })
    )
    
    class Meta:
        model = Order
        fields = ['payment_method', 'special_instructions']
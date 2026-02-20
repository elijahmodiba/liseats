import random
import string
from django.utils import timezone
from datetime import timedelta
from .models import OTP

def generate_otp(length=6):
    """Generate a random OTP code"""
    return ''.join(random.choices(string.digits, k=length))

def send_sms_otp(phone_number, otp_code):
    """Send OTP via SMS using Twilio"""
    from django.conf import settings
    
    if not settings.TWILIO_ACCOUNT_SID:
        print(f"Mock SMS: OTP {otp_code} sent to {phone_number}")
        return
    
    from twilio.rest import Client
    
    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    
    message = client.messages.create(
        body=f"Your OTP code is: {otp_code}. Valid for 10 minutes.",
        from_=settings.TWILIO_PHONE_NUMBER,
        to=phone_number
    )
    return message.sid

def send_whatsapp_otp(phone_number, otp_code):
    """Send OTP via WhatsApp"""
    from django.conf import settings
    
    if not settings.WHATSAPP_API_KEY:
        print(f"Mock WhatsApp: OTP {otp_code} sent to {phone_number}")
        return
    
    # Implementation depends on WhatsApp API service
    # This is a placeholder for actual implementation
    try:
        # Example with a WhatsApp API service
        import requests
        
        url = "https://api.whatsapp.com/send"
        payload = {
            'phone': phone_number,
            'message': f"Your OTP code is: {otp_code}. Valid for 10 minutes."
        }
        headers = {
            'Authorization': f'Bearer {settings.WHATSAPP_API_KEY}'
        }
        
        response = requests.post(url, json=payload, headers=headers)
        return response.status_code == 200
    except Exception as e:
        print(f"WhatsApp sending error: {e}")
        return False

def verify_otp(phone_number, otp_code):
    """Verify OTP code"""
    try:
        otp = OTP.objects.get(
            phone_number=phone_number,
            otp_code=otp_code,
            is_used=False
        )
        
        if timezone.now() > otp.expires_at:
            return False, "OTP expired"
        
        otp.is_used = True
        otp.save()
        return True, "OTP verified"
    except OTP.DoesNotExist:
        return False, "Invalid OTP"
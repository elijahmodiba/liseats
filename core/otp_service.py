import random
import string
from abc import ABC, abstractmethod
from django.conf import settings

class OTPService(ABC):
    @abstractmethod
    def send_otp(self, phone_number: str, otp: str) -> bool:
        pass

class TwilioService(OTPService):
    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.phone_number = settings.TWILIO_PHONE_NUMBER
        
    def send_otp(self, phone_number: str, otp: str) -> bool:
        try:
            from twilio.rest import Client
            
            client = Client(self.account_sid, self.auth_token)
            
            message = client.messages.create(
                body=f"Your OTP code is: {otp}. Valid for 10 minutes.",
                from_=self.phone_number,
                to=phone_number
            )
            return True
        except Exception as e:
            print(f"Twilio error: {e}")
            return False

class WhatsAppService(OTPService):
    def __init__(self):
        self.api_key = settings.WHATSAPP_API_KEY
        self.api_secret = settings.WHATSAPP_API_SECRET
        
    def send_otp(self, phone_number: str, otp: str) -> bool:
        try:
            # This is a placeholder - actual implementation depends on
            # the WhatsApp Business API provider you choose
            import requests
            
            # Example with Vonage/WhatsApp API
            url = "https://messages-sandbox.nexmo.com/v0.1/messages"
            payload = {
                "from": {"type": "whatsapp", "number": "14157386170"},
                "to": {"type": "whatsapp", "number": phone_number},
                "message": {
                    "content": {
                        "type": "text",
                        "text": f"Your OTP code is: {otp}. Valid for 10 minutes."
                    }
                }
            }
            
            headers = {
                "Authorization": f"Basic {self.api_key}:{self.api_secret}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(url, json=payload, headers=headers)
            return response.status_code == 202
        except Exception as e:
            print(f"WhatsApp API error: {e}")
            return False

class MockOTPService(OTPService):
    """Mock service for development/testing"""
    def send_otp(self, phone_number: str, otp: str) -> bool:
        print(f"Mock OTP sent to {phone_number}: {otp}")
        return True

def get_otp_service() -> OTPService:
    """Factory function to get appropriate OTP service"""
    if settings.TWILIO_ACCOUNT_SID:
        return TwilioService()
    elif settings.WHATSAPP_API_KEY:
        return WhatsAppService()
    else:
        return MockOTPService()
from django.urls import path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
import hmac
import hashlib
import json
from django.conf import settings
from .models import Payment, PaymentStatus

app_name = 'api_payments'

class PaystackWebhookAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        paystack_signature = request.headers.get('x-paystack-signature', '')
        secret = getattr(settings, 'PAYSTACK_SECRET_KEY', '')

        # HMAC SHA512 Signature verification
        computed_hmac = hmac.new(secret.encode('utf-8'), request.body, hashlib.sha512).hexdigest()
        if not hmac.compare_digest(computed_hmac, paystack_signature):
            return Response({'error': 'Invalid signature'}, status=400)

        data = json.loads(request.body)
        event = data.get('event')

        if event == 'charge.success':
            reference = data['data']['reference']
            try:
                payment = Payment.objects.get(reference=reference)
                payment.status = PaymentStatus.SUCCESS
                payment.raw_response = data
                payment.save()
                
                # Activate user subscription
                if payment.subscription:
                    payment.subscription.status = 'ACTIVE'
                    payment.subscription.save()
            except Payment.DoesNotExist:
                pass

        return Response({'status': 'webhook processed'})

urlpatterns = [
    path('webhook/', PaystackWebhookAPIView.as_view(), name='webhook'),
]

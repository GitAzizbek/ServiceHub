from paytechuz.gateways.payme import PaymeGateway
from django.conf import settings
import os

def create_payment(order_id, amount):
    payme = PaymeGateway(
        payme_id=os.getenv('PAYME_MERCHANT_ID'),
        payme_key=os.getenv('PAYME_MERCHANT_KEY'),
        is_test_mode=True
    )
    payme_link = payme.create_payment(
        id=order_id,
        amount=int(amount * 100),
        return_url=f"{settings.FRONTEND_URL}/payment_return/{order_id}"
    )

    return payme_link
from rest_framework import serializers
from .models import OrderModel, Payment
from apps.users.serializers import UserSerializer
from apps.services.serializers import ServiceDetailSerializer


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    client = UserSerializer()
    worker = UserSerializer()
    service = ServiceDetailSerializer()
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = OrderModel
        fields = '__all__'

class OrderValidationSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderModel
        fields = '__all__'

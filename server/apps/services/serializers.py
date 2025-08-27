from rest_framework import serializers
from .models import ServiceModel
from apps.users.serializers import UserSerializer


class ServiceCreateSerializer(serializers.ModelSerializer):
    worker = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = ServiceModel
        fields = ['name', 'price', 'worker']
        
class ServiceDetailSerializer(serializers.ModelSerializer):
    worker = UserSerializer()

    class Meta:
        model = ServiceModel
        fields = '__all__'


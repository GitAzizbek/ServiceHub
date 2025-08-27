from rest_framework import serializers
from .models import User


class RegisterValidationSerializer(serializers.Serializer):
    ROLE_CHOICES = [
        ('worker', 'Ishchi'),
        ('client', 'Mijoz'),
    ]

    username = serializers.CharField()
    password = serializers.CharField()
    role = serializers.ChoiceField(choices=ROLE_CHOICES, default="client")

class LoginValidationSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'role', 'date_joined']


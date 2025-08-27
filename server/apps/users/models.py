from django.contrib.auth.models import AbstractUser
from django.db import models
from .managers import CustomUserManager
    
class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('worker', 'Ishchi'),
        ('client', 'Mijoz')
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="client")

    objects = CustomUserManager()

    def __str__(self):
        return self.username
    
    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
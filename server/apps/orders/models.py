from apps.common.models import BaseModel
from django.db import models

class OrderModel(BaseModel):
    STATUS_CHOICES = [
        ('pending', "Jarayonda"),
        ('paid', "To'landi"),
        ('canceled', "Bekor qilingan"),
        ('completed', "Bajarilgan")
    ]

    order_id = models.CharField(max_length=20)
    client = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name="order_client")
    worker = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name="order_worker")
    service = models.ForeignKey('services.ServiceModel', on_delete=models.CASCADE)
    total_price = models.DecimalField(max_digits=100, decimal_places=1, default=0)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")

    def __str__(self):
        return f"{self.order_id} - order"
    
    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"


class Payment(BaseModel):
    STATUS_CHOICES = (
        ('prepared', "To'lov yaratildi"),
        ('success', "Muvaffaqqiyatli tolov"),
        ("failed", "Tolov qilishda Xatolik")
    )

    amount = models.DecimalField(max_digits=100, decimal_places=1)
    transaction_id = models.CharField(max_length=100, blank=True)
    order = models.ForeignKey(OrderModel, on_delete=models.CASCADE, related_name="payments")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    provider = models.CharField(max_length=50, default="fake")

    is_success = models.BooleanField(default=False)
    

    def __str__(self):
        return self.transaction_id
    
    class Meta:
        verbose_name = "To'lov"
        verbose_name_plural = "To'lovlar"
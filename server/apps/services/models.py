from django.db import models
from apps.common.models import BaseModel


class ServiceModel(BaseModel):
    name = models.CharField(max_length=1000)
    price = models.DecimalField(max_digits=100, decimal_places=1)

    worker = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Xizmat"
        verbose_name_plural = "Xizmatlar"
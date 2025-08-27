from django.contrib import admin
from .models import OrderModel, Payment
from unfold.admin import ModelAdmin

@admin.register(OrderModel)
class OrderAdmin(ModelAdmin):
    list_display = ('order_id', 'total_price',)

@admin.register(Payment)
class PaymentAdmin(ModelAdmin):
    list_display = ('transaction_id', 'is_success',)
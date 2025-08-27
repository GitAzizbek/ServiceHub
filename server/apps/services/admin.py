from django.contrib import admin
from .models import ServiceModel
from unfold.admin import ModelAdmin

@admin.register(ServiceModel)
class ServiceAdmin(ModelAdmin):
    list_display = ('name', 'price',)
from django.urls import path
from .views import OrderView, PaymeWebhookView


urlpatterns = [
    path('order/', OrderView.as_view()),
    path('payment_callback/', PaymeWebhookView.as_view()),
]
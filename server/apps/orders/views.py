from rest_framework.views import APIView
from apps.common.permissions import IsAdmin, IsClient, IsWorker
from .serializers import OrderSerializer, PaymentSerializer, OrderValidationSerializer
from .models import OrderModel, Payment
from rest_framework.permissions import IsAuthenticated
from apps.common.responses import SuccessResponse, ErrorResponse
from apps.services.models import ServiceModel
from apps.common.utils import generate_order_id
from drf_yasg.utils import swagger_auto_schema
from django.views.decorators.csrf import csrf_exempt
from paytechuz.integrations.django.views import BasePaymeWebhookView
from django.db import transaction as db_transaction
from .services import create_payment
from apps.common.pagination import Pagination
from .filters import OrderFilter
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


channel_layer = get_channel_layer()


class OrderView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsClient()]
        return [IsAuthenticated()]
    
    @swagger_auto_schema(
            request_body=OrderValidationSerializer,
            responses={
                201: "Order successfully created",
                400: "Service id is required",
                404: "Service not found"
            }
    )
    def post(self, request):
        service_id = request.data.get('service_id')

        if not service_id:
            return ErrorResponse(
                error="Required",
                message="Service id is required",
                status=400,
                path=request.path,
                method=request.method
            )
        
        try:
            service = ServiceModel.objects.get(id=service_id)
        except ServiceModel.DoesNotExist:
            return ErrorResponse(
                error="Not found",
                message="Service not found",
                status=404,
                path=request.path,
                method=request.method
            )
        
        order = OrderModel.objects.create(
            service=service,
            order_id = generate_order_id(),
            client=request.user,
            worker=service.worker,
            total_price=service.price
        )

        payment = Payment.objects.create(
            amount=order.total_price,
            order=order,
            provider="Payme",
            status="prepared"
        )

        async_to_sync(channel_layer.group_send)(
            f"user_{order.worker.id}",
            {
                "type": "order_notification",
                "data": {
                    "message": "Yangi buyurtma yaratildi",
                    "order_id": order.order_id,
                    "client": order.client.username,
                    "service": order.service.name
                }
            }
        )
        print(f"Sending real-time notification for order {order.order_id}")
        
        link = create_payment(order_id=order.order_id, amount=payment.amount)
        
        serializer = OrderSerializer(order)

        return SuccessResponse(
            data={
                "data": serializer.data,
                "payment_link": link
            },
            message="Order successfully created",
            status=201
        )
    
    def get(self, request):
        orders = OrderModel.objects.all()

        if request.user.role == "client":
            orders = orders.filter(client=request.user)
        elif request.user.role == "worker":
            orders = orders.filter(worker=request.user)

        filterset = OrderFilter(request.GET, queryset=orders, request=request)
        filtered_data = filterset.qs

        paginator = Pagination()
        paginated_data = paginator.paginate_queryset(filtered_data, request=request)

        serializer = OrderSerializer(paginated_data, many=True)

        return paginator.get_paginated_response(serializer.data)
    
class PaymeWebhookView(BasePaymeWebhookView):
    def successfully_payment(self, params, transaction):
        try:
            order = OrderModel.objects.get(order_id=transaction.account_id)
        except OrderModel.DoesNotExist:
            return

        payment, created = Payment.objects.get_or_create(
            order=order,
            amount=order.total_price,
            status="success",
            provider="Payme",
            is_success = True
        )
        
        with db_transaction.atomic():
            order.status = 'paid'
            payment.status = 'success'
            payment.is_success = True
            payment.transaction_id = transaction.id
            order.save()
            payment.save()

        async_to_sync(channel_layer.group_send)(
            f"user_{order.client.id}",
            {
                "type": "order_notification",
                "data": {
                    "message": "Buyurtmangiz qabul qilindi",
                    "order_id": order.order_id,
                    "worker": order.worker.username,
                    "service": order.service.name
                }
            }
        )
        
        
    def cancelled_payment(self, params, transaction):
        try:
            order = OrderModel.objects.get(order_id=transaction.account_id)
        except OrderModel.DoesNotExist:
            return

        payment, created = Payment.objects.get_or_create(
            order=order,
            amount=order.total_price,
            status="failed",
            provider="Payme",
            is_success = False
        )

        with db_transaction.atomic():
            order.status = 'canceled'
            payment.status = 'failed'
            payment.transaction_id = transaction.id
            order.save()
            payment.save()

        async_to_sync(channel_layer.group_send)(
            f"user_{order.client.id}",
            {
                "type": "order_notification",
                "data": {
                    "message": "Buyurtmangiz bekor qilindi",
                    "order_id": order.order_id,
                    "worker": order.worker.username,
                    "service": order.service.name
                }
            }
        )
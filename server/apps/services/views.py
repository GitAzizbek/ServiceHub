from .serializers import ServiceCreateSerializer, ServiceDetailSerializer
from rest_framework.views import APIView
from apps.common.permissions import IsWorker, IsAdmin, IsClient
from .models import ServiceModel
from apps.common.responses import SuccessResponse, ErrorResponse
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from apps.common.pagination import Pagination
from .filters import ServiceFilter


class ServiceView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsWorker()]
        return [IsAuthenticated()]
    
    @swagger_auto_schema(request_body=ServiceCreateSerializer, responses={201: "Successfully created"})
    def post(self, request):
        serializer = ServiceCreateSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            serializer.save()

            return SuccessResponse(
                data=serializer.data,
                message="Successfully created",
                status=201
            )
        return ErrorResponse(
            error="Validation error",
            message=serializer.errors,
            status=400,
            path=request.path,
            method=request.method
        )
    
    @swagger_auto_schema(responses={200: "Paginated data successfully listed"})
    def get(self, request):
        services = ServiceModel.objects.all()

        if request.user.role == "worker":
            services = services.filter(worker=request.user)

        filterset = ServiceFilter(request.GET, queryset=services, request=request)
        filtered_data = filterset.qs

        paginator = Pagination()
        paginated_data = paginator.paginate_queryset(filtered_data, request=request)

        serializer = ServiceDetailSerializer(paginated_data, many=True)

        return paginator.get_paginated_response(serializer.data)
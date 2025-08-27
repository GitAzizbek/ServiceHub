from rest_framework.views import APIView
from .serializers import RegisterValidationSerializer, LoginValidationSerializer, UserSerializer
from .models import User
from apps.common.responses import SuccessResponse, ErrorResponse
from apps.common.permissions import IsAdmin, IsClient, IsWorker
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from django.db import IntegrityError

class RegisterView(APIView):
    @swagger_auto_schema(
        request_body=RegisterValidationSerializer,
        responses={201: "Registered successfully"}
    )
    def post(self, request):
        serializer = RegisterValidationSerializer(data=request.data)

        if serializer.is_valid():
            try:
                user = User.objects.create(
                    username = serializer.validated_data['username'],
                    password = serializer.validated_data['password'],
                    role = serializer.validated_data['role']
                )
            except IntegrityError:
                return ErrorResponse(
                    error="Already exists",
                    message="This user already registered",
                    status=400,
                    path=request.path,
                    method=request.method
                )
            
            user.set_password(serializer.validated_data['password'])
            user.save()
            
            refresh_token = RefreshToken.for_user(user=user)

            data = {
                'access': str(refresh_token.access_token),
                "refresh": str(refresh_token),
                "user": serializer.data
            }

            return SuccessResponse(
                data=data,
                message="Registered successfully",
                status=201
            )
            
        return ErrorResponse(
            error="Validation error",
            message=serializer.errors,
            status=400,
            path=request.path,
            method=request.method
        )
    
class LoginView(APIView):
    @swagger_auto_schema(
        request_body=LoginValidationSerializer,
        responses={200: "Login successfully"}
    )
    def post(self, request):
        serializer = LoginValidationSerializer(data=request.data)

        if serializer.is_valid():
            user = authenticate(request, username=serializer.validated_data['username'], password=serializer.validated_data['password'])
        
            if user is None:
                return ErrorResponse(
                    error="Invalid credentials",
                    message="Invalid username or password",
                    status=401,
                    path=request.path,
                    method=request.method
                )
            
            refresh_token = RefreshToken.for_user(user=user)

            data = {
                'access': str(refresh_token.access_token),
                "refresh": str(refresh_token),
                "user": UserSerializer(user).data
            }
            
            return SuccessResponse(
                data=data,
                message="Login successfully",
                status=200
            )
        
        return ErrorResponse(
            error="Validation error",
            message=serializer.errors,
            status=400,
            path=request.path,
            method=request.method
        )
    
class UsersListView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: "Users successfully listed"}
    )
    def get(self, request):
        queryset = User.objects.all()

        if request.user.role != 'admin':
            queryset = queryset.filter(pk=request.user.pk)

        serializer = UserSerializer(queryset, many=True)

        return SuccessResponse(
            data=serializer.data,
            message="Users list successfully listed",
            status=200
        )
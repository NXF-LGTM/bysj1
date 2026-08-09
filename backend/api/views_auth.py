"""
api/views_auth.py — 用户认证/用户 CRUD
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import get_user_model
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from api.serializers import UserSerializer, UserCreateSerializer, PasswordUpdateSerializer

User = get_user_model()


@method_decorator(csrf_exempt, name='dispatch')
class UserViewSet(viewsets.ModelViewSet):
    """
    用户管理 API 视图集
    提供用户的 CRUD 操作和登录/登出/改密码功能
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        return [permissions.AllowAny() for _ in [0]]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        elif self.action == "update_password":
            return PasswordUpdateSerializer
        return UserSerializer

    @swagger_auto_schema(operation_summary="获取用户列表")
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response({"code": 200, "message": "Success", "data": serializer.data})

    @swagger_auto_schema(operation_summary="获取单个用户")
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({"code": 200, "message": "Success", "data": serializer.data})

    @swagger_auto_schema(operation_summary="创建新用户", request_body=UserCreateSerializer)
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            return Response(
                {"code": 200, "message": "用户创建成功", "data": serializer.data},
                status=status.HTTP_201_CREATED,
            )
        return Response(
            {"code": 400, "message": "参数校验失败", "data": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @swagger_auto_schema(
        operation_summary="用户登录",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["username", "password"],
            properties={
                "username": openapi.Schema(type=openapi.TYPE_STRING),
                "password": openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
    )
    @action(detail=False, methods=["post"])
    def login(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            return Response({
                "code": 200,
                "message": "登录成功",
                "data": {
                    "user_id": user.id,
                    "username": user.username,
                    "role": user.role,
                    "email": user.email,
                },
            })
        return Response(
            {"code": 400, "message": "用户名或密码错误", "data": None},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @swagger_auto_schema(operation_summary="用户登出")
    @action(detail=False, methods=["post"])
    def logout(self, request):
        logout(request)
        return Response({"code": 200, "message": "登出成功", "data": None})

    @swagger_auto_schema(
        operation_summary="更新密码",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["userid", "current_password", "new_password", "confirm_password"],
            properties={
                "userid": openapi.Schema(type=openapi.TYPE_INTEGER),
                "current_password": openapi.Schema(type=openapi.TYPE_STRING),
                "new_password": openapi.Schema(type=openapi.TYPE_STRING, minLength=6),
                "confirm_password": openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
    )
    @action(detail=False, methods=["post"])
    def update_password(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"code": 200, "message": "密码更新成功", "data": None})
        return Response(
            {"code": 400, "message": "参数校验失败", "data": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

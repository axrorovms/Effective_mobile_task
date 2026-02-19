from django.contrib.auth import authenticate
from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics, permissions, status, views, viewsets
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from .authentication import generate_access_token
from .models import AccessRoleRule, BusinessElement, Role, User
from .permissions import IsAdminRole
from .serializers import (AccessRoleRuleSerializer, BusinessElementSerializer,
                          LoginSerializer, RoleSerializer,
                          UserRegistrationSerializer, UserSerializer)


class RegisterView(views.APIView):
    permission_classes = [permissions.AllowAny]
    parser_classes = (FormParser, MultiPartParser)

    @swagger_auto_schema(request_body=UserRegistrationSerializer)
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token = generate_access_token(user)
            return Response({
                "message": "User registered successfully",
                "user": UserSerializer(user).data,
                "token": token
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]
    parser_classes = (FormParser, MultiPartParser)

    @swagger_auto_schema(request_body=LoginSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']

            # We need to manually authenticate because we have a custom user model
            # and might not be using the standard backend fully, but authenticate()
            # should work if USERNAME_FIELD is email.
            user = authenticate(request, username=email, password=password)

            if user and user.is_active:
                token = generate_access_token(user)
                return Response({
                    "message": "Login successful",
                    "token": token,
                    "user": UserSerializer(user).data
                })
            return Response(
                {"error": "Invalid credentials or inactive account"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(views.APIView):
    # JWT is stateless, so logout is client-side (delete token).
    # We just return success.
    @swagger_auto_schema(request_body=None)  # Explicitly no body
    def post(self, request):
        return Response({"message": "Logout successful (clear token on client)"})


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    parser_classes = (FormParser, MultiPartParser)

    # We expect request.user to be set by Middleware or Authentication class
    def get_object(self):
        return self.request.user

    def get_queryset(self):
        return User.objects.none()  # Not used


class DeleteUserView(views.APIView):
    def delete(self, request):
        user = request.user
        if not user or not user.is_authenticated:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        user.is_active = False
        user.save()
        return Response(
            {"message": "Account deleted (soft delete)"},
            status=status.HTTP_204_NO_CONTENT
        )


# Admin API
class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAdminRole]
    parser_classes = (FormParser, MultiPartParser)


class BusinessElementViewSet(viewsets.ModelViewSet):
    queryset = BusinessElement.objects.all()
    serializer_class = BusinessElementSerializer
    permission_classes = [IsAdminRole]
    parser_classes = (FormParser, MultiPartParser)


class AccessRoleRuleViewSet(viewsets.ModelViewSet):
    queryset = AccessRoleRule.objects.all()
    serializer_class = AccessRoleRuleSerializer
    permission_classes = [IsAdminRole]
    parser_classes = (FormParser, MultiPartParser)

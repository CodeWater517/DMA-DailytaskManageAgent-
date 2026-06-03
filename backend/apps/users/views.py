from django.contrib.auth import get_user_model
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import AccessToken

from apps.common.responses import api_success
from apps.users.serializers import LoginSerializer, RegisterSerializer, UserSerializer


def auth_payload(user):
    return {
        "token": str(AccessToken.for_user(user)),
        "user": UserSerializer(user).data,
    }


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return api_success(auth_payload(user))


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        password = serializer.validated_data["password"]
        User = get_user_model()
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist as exc:
            raise ValidationError("Invalid email or password") from exc
        if not user.check_password(password):
            raise ValidationError("Invalid email or password")
        return api_success(auth_payload(user))


class MeView(APIView):
    def get(self, request):
        return api_success(UserSerializer(request.user).data)

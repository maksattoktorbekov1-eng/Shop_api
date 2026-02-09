from django.contrib.auth import authenticate
from django.contrib.auth.models import User

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from rest_framework.authtoken.models import Token

from .serializers import (
    RegisterValidateSerializer,
    AuthValidateSerializer,
    ConfirmationSerializer
)

from users.services.confirmation_code import (
    generate_code,
    save_confirmation_code,
    get_confirmation_code,
    delete_confirmation_code
)

class ConfirmAccountAPIView(APIView):
    def post(self, request):
        serializer = ConfirmationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        input_code = serializer.validated_data["code"]

        redis_code = get_confirmation_code(user.id)

        if redis_code is None:
            return Response(
                {"error": "Код истёк или не найден"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if redis_code != input_code:
            return Response(
                {"error": "Неверный код подтверждения"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ код использован → удалить
        delete_confirmation_code(user.id)

        user.is_active = True
        user.save(update_fields=["is_active"])

        return Response(
            {"message": "Аккаунт успешно подтверждён"},
            status=status.HTTP_200_OK
        )

class LoginAPIView(APIView):
    def post(self, request):
        serializer = AuthValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = authenticate(
            username=serializer.validated_data["email"],
            password=serializer.validated_data["password"]
        )

        if user is None:
            return Response(
                {"error": "Неверные данные"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_active:
            return Response(
                {"error": "Аккаунт не подтверждён"},
                status=status.HTTP_403_FORBIDDEN
            )

        token, _ = Token.objects.get_or_create(user=user)

        return Response(
            {"token": token.key},
            status=status.HTTP_200_OK
        )

class RegisterAPIView(APIView):
    def post(self, request):
        serializer = RegisterValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save(is_active=False)

        code = generate_code()
        save_confirmation_code(user.id, code)

        # TODO: отправка email / sms
        print(f"CONFIRMATION CODE for {user.email}: {code}")

        return Response(
            {
                "message": "Код подтверждения отправлен",
            },
            status=status.HTTP_201_CREATED
        )

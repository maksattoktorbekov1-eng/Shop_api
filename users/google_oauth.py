import os
import requests
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework.generics import CreateAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from users.serializers import OAuthCodeSerializer

User = get_user_model()


class GoogleLoginApiView(CreateAPIView):
    serializer_class = OAuthCodeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        code = serializer.validated_data["code"]

        # 1️⃣ Получаем access_token от Google
        token_response = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": os.environ.get("GOOGLE_CLIENT_ID"),
                "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET"),
                "redirect_uri": os.environ.get("GOOGLE_REDIRECT_URI"),
                "grant_type": "authorization_code",
            },
        )

        if token_response.status_code != 200:
            return Response(
                {"error": "Failed to get token from Google", "details": token_response.json()},
                status=status.HTTP_400_BAD_REQUEST
            )

        access_token = token_response.json().get("access_token")
        if not access_token:
            return Response(
                {"error": "No access token returned by Google"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2️⃣ Получаем данные пользователя
        user_info_response = requests.get(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {access_token}"}
        )

        if user_info_response.status_code != 200:
            return Response(
                {"error": "Failed to get user info from Google", "details": user_info_response.json()},
                status=status.HTTP_400_BAD_REQUEST
            )

        user_info = user_info_response.json()
        email = user_info.get("email")
        if not email:
            return Response(
                {"error": "Email not provided by Google"},
                status=status.HTTP_400_BAD_REQUEST
            )

        first_name = user_info.get("given_name", "")
        last_name = user_info.get("family_name", "")

        # 3️⃣ Создаём или обновляем пользователя
        user, created = User.objects.update_or_create(
            email=email,
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "registration_source": "google",
                "is_active": True,
                "last_login": timezone.now(),
            }
        )

        # 4️⃣ Генерируем JWT
        refresh = RefreshToken.for_user(user)

        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "source": user.registration_source,
            }
        })

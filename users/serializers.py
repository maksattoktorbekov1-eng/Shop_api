from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from users.services.confirmation_code import get_confirmation_code
from users.models import CustomUser


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # add custom claims if needed
        return token


class UserBaseSerializer(serializers.Serializer):
    email = serializers.CharField(max_length=150)
    password = serializers.CharField()

class AuthValidateSerializer(UserBaseSerializer):
    pass

class RegisterValidateSerializer(UserBaseSerializer):
    def validate_email(self, email):
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError('User уже существует!')
        return email


class ConfirmationSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    code = serializers.CharField(max_length=6)

    def validate(self, attrs):
        user_id = attrs.get('user_id')
        code = attrs.get('code')

        
        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            raise ValidationError('User не существует!')

       
        redis_code = get_confirmation_code(user.id)
        if redis_code is None:
            raise ValidationError('Код подтверждения не найден или истёк!')

        if redis_code != code:
            raise ValidationError('Неверный код подтверждения!')

        attrs['user'] = user 
        return attrs


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['birthdate'] = str(user.birthdate) if user.birthdate else None
        return token

class OAuthCodeSerializer(serializers.Serializer):
    code = serializers.CharField()

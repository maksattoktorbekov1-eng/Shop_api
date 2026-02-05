from django.core.validators import RegexValidator
from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied
from datetime import datetime , date

phone_validator = RegexValidator(
    regex=r'^\+996\d{9}$',
    message="Номер телефона должен быть в формате: '+996XXXXXXXXX'."
)

class IsAdultValidator(BasePermission):
    def has_permission(self, request, view):
        if request.method != 'POST':
            
            return True
        birthdate_str = request.data.get('birthdate')
        if not birthdate_str:
            raise PermissionDenied("Укажите дату рождения, чтобы зарегистрироваться")
        try:
            birthdate = datetime.strptime(birthdate_str, "%Y-%m-%d").date
        
        except (ValueError, TypeError):
         
          raise PermissionDenied("Неверный формат даты рождения!")
        today = date.today()
        age = today.year - birthdate.year - ((today.month, today.day)<(birthdate.month, birthdate.day))
        if age <18:
            raise PermissionDenied("Вам должно быть не меньше 18 лет, чтобы зарегистрироваться!")
        return True    

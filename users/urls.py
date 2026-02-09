from django.urls import path
from users.views import RegisterAPIView, LoginAPIView, ConfirmAccountAPIView
from users.google_oauth import GoogleLoginApiView

urlpatterns = [
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('confirm/', ConfirmAccountAPIView.as_view(), name='confirm'),
    
    path('google-login/', GoogleLoginApiView.as_view(), name='google-login'),
]

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView
)
from django.urls import path
from . import views

urlpatterns = [
    
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    
    path('signup/',view = views.signup_view.as_view(), name='signup'),
    path('signin/',view = views.signin_view.as_view(),name='signin'),
    path('email/send_otp/',views.verification_email_send_view.as_view(),name='send_otp_email'),
    path('email/verify_otp/',views.verification_email_verify_view.as_view(),name='reset_pass'),
    path('password/change/',views.change_password_view.as_view(),name='change_pass'),
    path('password/reset/email/',views.reset_password_email_view.as_view(),name='reset_pass_email'),
    path('password/reset/<uid>/<token>/',views.reset_password_view.as_view(),name='reset_pass'),

    
]
# from Utils.permissions import IsConsumer, IsMerchant, IsSupplier
from django.contrib.auth.tokens import default_token_generator
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.models import update_last_login
from rest_framework.decorators import api_view
from django.contrib.auth import authenticate
from rest_framework.response import Response
from django.utils.encoding import smart_str
from rest_framework.views import APIView
from .renderers import custome_renderer
# from account.models import Merchant
from rest_framework import viewsets
from rest_framework import status
from . import serializers
from .models import user

def get_tokens_for_user(user):
    
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }
    
class signup_view(APIView):
    # renderer_classes = [custome_renderer]
    def post(self,request,format = None):
        serializer = serializers.signup_serializer(data = request.data)
        if serializer.is_valid(raise_exception=True):
            user = serializer.save()
            token = get_tokens_for_user(user=user)
            data = {
                "msg": "Signup successful. Verify your email to enable full access.",
                "user": {"id": user.id, "email": user.email, "uname": user.uname}
            }
            return Response(data, status=status.HTTP_201_CREATED) 
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

class signin_view(APIView):
    renderer_classes = [custome_renderer]

    def post(self, request, format=None):
        serializer = serializers.signin_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data
        email = validated.get("email")
        password = validated.get("password")

        user = authenticate(email=email, password=password)
        if user is None:
            # Generic auth failure (do not reveal whether email exists)
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.is_active:
            return Response({"detail": "Account disabled, contact support."}, status=status.HTTP_403_FORBIDDEN)

        if not user.is_email_verified:
            return Response({"detail": "Email not verified."}, status=status.HTTP_403_FORBIDDEN)

        # if not user.is_phone_number_verified:
            # return Response({"detail": "Phone number not verified."}, status=status.HTTP_403_FORBIDDEN)

        token = get_tokens_for_user(user=user)

        update_last_login(None, user)

        resp = {
            "msg": "Signin successful",
            "user": {"id": user.id, "email": user.email, "uname": user.uname},
            "token": token,
        }
        return Response(resp, status=status.HTTP_200_OK)

class verification_email_send_view(APIView):
    renderer_classes = [custome_renderer]
    def post(self,request,format = None):
        serializer = serializers.send_otp_email_serializer(data = request.data, context = {'request':request})
        if serializer.is_valid(raise_exception=True):
            return Response({'msg':'Otp sent successfully to the email!'},status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

class verification_email_verify_view(APIView):
    renderer_classes = [custome_renderer]

    def get(self, request, format = None):
        uid = request.query_params.get('uid')
        token = request.query_params.get('token')
        
        if not uid or not token:
            return Response({"error": "Missing uid or token."}, status=status.HTTP_400_BAD_REQUEST)
        
        try:

            user_id = smart_str(urlsafe_base64_decode(uid))
            _user = user.objects.get(id = user_id)
          
            return Response(
                {"error": "Invalid or expired verification link."},
                status=status.HTTP_400_BAD_REQUEST
            )

            _user.is_active = True 
            _user.is_email_verified = True
            _user.email_token = ''
            _user.save()

            return Response({"message": "Email verified successfully!"}, status=status.HTTP_200_OK)
       
        except (user.DoesNotExist, ValueError, TypeError, BaseException) as identifier:
            print(identifier)
            return Response({"error": f"Invalid UID or user does not exist {identifier}"}, status=status.HTTP_400_BAD_REQUEST)
    
    def post(self,request,format = None):
        serializer = serializers.verify_otp_email_serializer(data = request.data)
        if serializer.is_valid(raise_exception=True):
            email = serializer.data.get('email')
            otp = serializer.data.get('otp')

            _user = user.objects.get(email = email)
            if not _user:
                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
            
            if _user.email_otp != otp:
                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

            _user.is_email_verified = True
            _user.save()

            return Response({'msg':"User's email is verified"},status=status.HTTP_200_OK)
   
class change_password_view(APIView):
    renderer_classes = [custome_renderer]
    permission_classes = [IsAuthenticated]
    def post(self,request,format = None):
        serializer = serializers.change_password_serializer(data = request.data, context = {'user':request.user})
        if serializer.is_valid(raise_exception=True):
            return Response({'msg':'Password Changed !'},status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    
class reset_password_email_view(APIView):
    renderer_classes = [custome_renderer]
    def post(self,request,format = None):
        serializer = serializers.reset_password_email_serializer(data = request.data, context = {'request':request})
        if serializer.is_valid(raise_exception=True):
            return Response({'msg':'Password reset mail sent, please check your E-mail'},status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    
class reset_password_view(APIView):
    renderer_classes = [custome_renderer]
    def post(self, request, uid, token, format = None):
        serializer = serializers.reset_password_serializer(data = request.data, context = {'uid':uid,'token':token})
        if serializer.is_valid(raise_exception=True):
            return Response({'msg':'Password reset!'},status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

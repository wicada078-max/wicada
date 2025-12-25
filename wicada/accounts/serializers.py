from django.utils.encoding import smart_str, force_bytes, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from rest_framework import serializers
from .models import user
import random
from Utils.utils import Utils

class signup_serializer(serializers.ModelSerializer):
    password2 = serializers.CharField(style = {'input_type':'password'},write_only = True)

    class Meta:
        model = user
        fields = ['phone_number','email','uname','password','password2']

        extra_kwargs = {
            'password':{
                'write_only':True
                },
            'password2':{
                'write_only':True
                }
        }
    
    def validate(self, data):
        password = data.get('password')
        password2 = data.get('password2')

        if password != password2:
            raise serializers.ValidationError('Password and confirm password does not match !')
        return data
    
    def create(self, validated_data):
        return user.objects.create_user(
            uname=validated_data['uname'],
            email=validated_data['email'],
            phone_number=validated_data['phone_number'],
            password=validated_data['password']
        )

class signin_serializer(serializers.ModelSerializer):
    email = serializers.EmailField(max_length = 255)
    class Meta:
        model = user
        fields = ['email','password']

class change_password_serializer(serializers.Serializer):
    old_password = serializers.CharField(style = {'input_type':'password'}, write_only = True)
    password = serializers.CharField(max_length = 15, min_length = 8, style = {'input_type':'password'}, write_only = True)
    password2 = serializers.CharField(max_length = 15, min_length = 8, style = {'input_type':'password'}, write_only = True)
    class Meta:
        fields = ['old_password','password','password2']

    def validate(self, data):
        print(data)
        old_password = data.get('old_password')
        password = data.get('password')
        password2 = data.get('password2')
        user = self.context.get('user')
        
        if password != password2:
            raise serializers.ValidationError('Password and confirm password does not match !')
        
        if not user.check_password(old_password):
            raise serializers.ValidationError('Old password not true !')
        
        user.set_password(password)
        user.save()
        return data

class reset_password_email_serializer(serializers.Serializer):
    email = serializers.EmailField(max_length = 255)

    class Meta:
        fields = ['email']
    
    def validate(self, data):
        email = data.get('email')
        if user.objects.filter(email = email).exists():
            user = user.objects.get(email = email)
            user_id = urlsafe_base64_encode(force_bytes(user.id))
            token = PasswordResetTokenGenerator().make_token(user)
            x = Utils.send_email(subject='Reset password', template_name='account/reset-password.html', recipient_list=[email],
                             request=self.context.get('request'),token=token, uid=user_id)
            return data
        else:
            raise ValidationError('You are not registered!')
        
class reset_password_serializer(serializers.Serializer):

    password = serializers.CharField(max_length = 15, min_length = 8, style = {'input_type':'password'}, write_only = True)
    password2 = serializers.CharField(max_length = 15, min_length = 8, style = {'input_type':'password'}, write_only = True)
    
    class Meta:
        fields = ['password','password2']
    
    def validate(self, data):

        try:
            password = data.get('password')
            password2 = data.get('password2')
            uid = self.context.get('uid')
            token = self.context.get('token')
            
            if password != password2:
                raise serializers.ValidationError('Password and confirm password does not match !')
            
            user_id = smart_str(urlsafe_base64_decode(uid))
            user = user.objects.get(id = user_id)

            if not PasswordResetTokenGenerator().check_token(user = user, token = token):
                raise ValidationError('Token is not valid or expired')
            user.set_password(password)
            user.save()
            return data
        except DjangoUnicodeDecodeError as identifier:
            PasswordResetTokenGenerator().check_token(user = user, token = token)
            raise ValidationError(f'Token is not valid or expired : {identifier}')


class send_otp_email_serializer(serializers.Serializer):
    email = serializers.CharField(max_length = 120)
    class Meta:
        fields = ['email']

    def validate_email(self, data):
        
        try:
            email = data
            _user = user.objects.get(email = email)

            if _user == None:
                raise serializers.ValidationError('Email doesn\'t exist')

            user_id = urlsafe_base64_encode(force_bytes(_user.id))
            token = default_token_generator.make_token(_user)

            subject = 'Email verification Link and Otp'
            otp = random.randint(111111,999999)
            _user.email_otp = otp 
            _user.email_token = token
            _user.save()

            email_status = Utils.send_email(subject=subject, template_name='verify-otp-email.html', recipient_list=[email],
                             request=self.context.get('request'), otp = str(otp), token=token, uid=user_id)
            
            return email_status
        except Exception as e:
            print(e)
            raise ValidationError(f'You are not registered!')


class verify_otp_email_serializer(serializers.Serializer):
    email = serializers.CharField(max_length = 120)
    otp = serializers.CharField(max_length = 120)
    class Meta:
        fields = ['otp']

# class MerchantSerializer(serializers.ModelSerializer):
    # class Meta:
    #     model = Merchant
    #     exclude = ['merchant_id','associated_user','account_tier']
from django.db import models
from django.contrib.auth.models import AbstractUser, PermissionsMixin
from .manager import UserManager

class user(AbstractUser,PermissionsMixin):
    
    username = None
    type_choice = [
        ('client', 'client'),
        ('staff','staff')
    ]
    
    email = models.EmailField(max_length = 100, unique=True, verbose_name="Email")
    phone_number  = models.CharField(max_length=15,unique=True,verbose_name="Phone Number")
    uname = models.CharField(max_length=255,unique= True, verbose_name="User Name")
    
    email_otp = models.CharField(max_length=6)
    email_token = models.CharField(max_length=255)
    phone_number_otp = models.CharField(max_length=6)
    
    is_email_verified = models.BooleanField(default=False)
    is_phone_number_verified = models.BooleanField(default=False)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['phone_number']
    objects = UserManager()
    
    def __str__(self):
        return f'{self.email} -> {self.username}'
    
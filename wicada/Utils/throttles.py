from rest_framework.throttling import ScopedRateThrottle

class LoginThrottle(ScopedRateThrottle):
    scope = "login"

class OTPThrottle(ScopedRateThrottle):
    scope = "otp"

class SignupThrottle(ScopedRateThrottle):
    scope = "signup"

class PasswordResetThrottle(ScopedRateThrottle):
    scope = "password_reset"

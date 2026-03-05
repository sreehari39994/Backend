from rest_framework import serializers

from .models import Face_Encode, Face_Verification


class SignupSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    username = serializers.EmailField()  
    password = serializers.CharField(write_only=True, min_length=6)

class LoginSerializer(serializers.Serializer):
    username = serializers.EmailField()
    password = serializers.CharField(write_only=True)

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

class RegisterFaceSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    image = serializers.ImageField()

class VerifyFaceSerializer(serializers.Serializer):
    image = serializers.ImageField()

class FaceVerificationStatsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Face_Verification
        fields = [
            "total_kyc_in_database",
            "successful_kyc",
            "failed_kycs",
            "is_active",
            "updated_at",
        ]


class FaceVerificationToggleSerializer(serializers.Serializer):
    is_active = serializers.BooleanField()

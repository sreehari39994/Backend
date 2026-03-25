from rest_framework import serializers

from .models import Face_Encode, Face_Verification, Student_Details


class SignupSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    username = serializers.EmailField()  
    password = serializers.CharField(write_only=True, min_length=6)
    admission_number = serializers.CharField(max_length=20)
    def validate_admission_number(self, value):
        if Student_Details.objects.filter(admission_number=value).exists():
            raise serializers.ValidationError("Admission number already exists")
        return value

class LoginSerializer(serializers.Serializer):
    username = serializers.EmailField()
    password = serializers.CharField(write_only=True)

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

class RegisterFaceSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, required=False, allow_null=True, allow_blank=True)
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


class FaceEncodeSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model  = Face_Encode
        fields = ["id", "name", "is_active", "image_url", "created_at"]

    def get_image_url(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None
    

class VerifyAdmissionSerializer(serializers.Serializer):
    admission_number = serializers.CharField(max_length=20)
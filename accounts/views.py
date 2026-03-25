from django.contrib.auth.models import User
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from django.contrib.auth import authenticate
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from .serializers import *
from .models import Face_Encode, Face_Verification, Student_Details
from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import transaction
import re


@permission_classes([AllowAny])
@extend_schema(request=SignupSerializer, responses={201: None})
@api_view(['POST'])
def signup(request):
    serializer = SignupSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    name = serializer.validated_data['name']
    email = serializer.validated_data['username']
    password = serializer.validated_data['password']
    admission_number = serializer.validated_data['admission_number']

    if User.objects.filter(username=email).exists():
        return Response(
            {"warning": "User already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=name
            )

            Student_Details.objects.create(
                user=user,
                admission_number=admission_number
            )

        return Response(
            {"message": "User created successfully"},
            status=status.HTTP_201_CREATED
        )

    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([AllowAny])
@extend_schema(request=LoginSerializer, responses={200: None})
def login(request):
    serializer = LoginSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data['username']
    password = serializer.validated_data['password']

    user = authenticate(username=email, password=password)

    if user is None:
        return Response(
            {"error": "Invalid email or password"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    refresh = RefreshToken.for_user(user)
    refresh['name'] = user.first_name
    refresh['is_superuser'] = user.is_superuser

    return Response({
        "message": "Login successful",
        "access": str(refresh.access_token),
        "refresh": str(refresh)
    }, status=status.HTTP_200_OK)

@extend_schema(request=LogoutSerializer)
@api_view(['POST'])
def logout(request):
    serializer = LogoutSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    try:
        token = RefreshToken(serializer.validated_data["refresh"])
        token.blacklist()
    except Exception:
        return Response({"error": "Invalid refresh token"}, status=status.HTTP_400_BAD_REQUEST)

    return Response({"message": "Logged out"}, status=status.HTTP_200_OK)


import insightface
import numpy as np
import cv2
from scipy.spatial.distance import cosine

face_app = insightface.app.FaceAnalysis()
face_app.prepare(ctx_id=0)


def get_face_embedding(image_file):
    file_bytes = np.asarray(bytearray(image_file.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    faces = face_app.get(img)

    if not faces:
        return None

    return faces[0].embedding

@extend_schema(
    request={
        "multipart/form-data": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "image": {"type": "string", "format": "binary"},
            },
            "required": ["image"],
        }
    }
)
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def register_face(request):
    serializer = RegisterFaceSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    name = serializer.validated_data.get("name")
    image = serializer.validated_data["image"]

    embedding = get_face_embedding(image)

    if embedding is None:
        return Response({"error": "No face detected"}, status=400)

    image.seek(0)
    Face_Encode.objects.create(
        name=name,
        face_encoding=embedding.tolist(),
        image=image,                     
    )

    return Response({"message": "Face registered successfully"})



def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))



@extend_schema(request={
        "multipart/form-data": {
            "type": "object",
            "properties": {
                "image": {"type": "string", "format": "binary"},
            },
            "required": ["image"],
        }
    })


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def verify_face(request):
    serializer = VerifyFaceSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    image = serializer.validated_data.get("image")
    if not image:
        return Response({"error": "Image required"}, status=400)

    stats, _ = Face_Verification.objects.get_or_create(id=1)

    input_embedding = get_face_embedding(image)

    if input_embedding is None:
        stats.feild_kycs += 1  
        stats.save(update_fields=["feild_kycs"])
        return Response({"match": False, "reason": "No face detected"})

    all_faces = Face_Encode.objects.filter(is_active=True)


    for face in all_faces:
        stored_embedding = np.array(face.face_encoding)
        distance = cosine(input_embedding, stored_embedding)

        if distance < 0.4:
            face.is_active = False
            face.save(update_fields=["is_active"])
            stats.successful_kyc += 1
            stats.save(update_fields=["successful_kyc"])
            return Response({"match": True, "name": face.name})

    stats.feild_kycs += 1  
    stats.save(update_fields=["feild_kycs"])
    return Response({"match": False})


def get_face_stats_row():
   
    obj, _ = Face_Verification.objects.get_or_create(id=1)
    return obj


@extend_schema(responses=FaceVerificationStatsSerializer)
@api_view(["GET"])
@permission_classes([IsAuthenticated]) 
def face_verification_stats(request):
    stats = get_face_stats_row()

    
    stats.total_kyc_in_database = Face_Encode.objects.count()
    stats.save(update_fields=["total_kyc_in_database"])

    return Response(FaceVerificationStatsSerializer(stats).data, status=status.HTTP_200_OK)


@extend_schema(request=FaceVerificationToggleSerializer, responses=FaceVerificationStatsSerializer)
@api_view(["POST"])
@permission_classes([IsAuthenticated, IsAdminUser])  
def face_verification_toggle(request):
    stats = get_face_stats_row()

    serializer = FaceVerificationToggleSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    stats.is_active = serializer.validated_data["is_active"]
    stats.save(update_fields=["is_active", "updated_at"])

    return Response(FaceVerificationStatsSerializer(stats).data, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated, IsAdminUser])
def list_registered_faces(request):
    
    qs = Face_Encode.objects.all().order_by("-id")

    status_param = request.query_params.get("status")
    if status_param == "active":
        qs = qs.filter(is_active=True)
    elif status_param == "inactive":
        qs = qs.filter(is_active=False)

    serializer = FaceEncodeSerializer(qs, many=True, context={"request": request})
    return Response(serializer.data)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated, IsAdminUser])
def delete_registered_face(request, face_id):
   
    try:
        face = Face_Encode.objects.get(id=face_id)
    except Face_Encode.DoesNotExist:
        return Response({"detail": "Face record not found."}, status=status.HTTP_404_NOT_FOUND)

    
    if face.image:
        face.image.delete(save=False)

    face.delete()
    return Response({"message": "Face record deleted successfully."}, status=200)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_admission_number(request):
    serializer = VerifyAdmissionSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    entered_admission_number = serializer.validated_data["admission_number"]

    try:
        student_details = Student_Details.objects.get(user=request.user)
    except Student_Details.DoesNotExist:
        return Response(
            {"error": "Student details not found for this user"},
            status=status.HTTP_404_NOT_FOUND
        )

    if student_details.admission_number != entered_admission_number:
        return Response(
            {"error": "Admission number does not match"},
            status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        {"message": "Admission number verified successfully"},
        status=status.HTTP_200_OK
    )
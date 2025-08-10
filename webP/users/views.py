from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status, permissions
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from django.contrib.auth.models import User
from .serializers import (
    RegisterStep1Serializer,
    ProfileSerializer,
    ProfilePhotoSerializer,
    AdSerializer,
)
from .models import Profile, ProfilePhoto, Ad

class HealthCheck(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response({"status": "ok"})


class RegisterStep1View(APIView):
    authentication_classes = []
    permission_classes = []
    parser_classes = [JSONParser]

    def post(self, request):
        serializer = RegisterStep1Serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "message": "Usuario registrado. Ahora inicia sesión para continuar con el paso 2.",
                "username": user.username,
                "email": user.email,
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RegisterStep2View(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        doc_type = request.data.get("document_type")
        doc_file = request.data.get("document_file")
        if not doc_type or not doc_file:
            return Response({"detail": "document_type y document_file son requeridos"}, status=400)

        profile, _ = Profile.objects.get_or_create(user=request.user)
        profile.document_type = doc_type
        profile.document_file = doc_file
        profile.is_documents_verified = False
        profile.save()
        return Response({
            "message": "Documento recibido. Queda pendiente de validación manual.",
            "document_type": profile.document_type,
        }, status=status.HTTP_200_OK)


class ProfileMeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        data = ProfileSerializer(profile).data
        data.update({
            "username": request.user.username,
            "document_type": profile.document_type,
            "is_documents_verified": profile.is_documents_verified,
            "payment_confirmed": profile.payment_confirmed,
        })
        return Response(data)

    def put(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        ser = ProfileSerializer(instance=profile, data=request.data, partial=True)
        if ser.is_valid():
            ser.save()
            return Response(ser.data)
        return Response(ser.errors, status=400)


class ProfilePhotoListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        photos = profile.photos.order_by("-created_at")
        return Response(ProfilePhotoSerializer(photos, many=True).data)

    def post(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        if profile.photos.count() >= 7:
            return Response({"detail": "Máximo 7 fotos"}, status=400)
        file = request.data.get("image")
        if not file:
            return Response({"detail": "image es requerido"}, status=400)
        photo = ProfilePhoto.objects.create(profile=profile, image=file)
        return Response(ProfilePhotoSerializer(photo).data, status=201)


class ProfilePhotoDeleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        try:
            photo = profile.photos.get(pk=pk)
        except ProfilePhoto.DoesNotExist:
            return Response({"detail": "No encontrada"}, status=404)
        photo.delete()
        return Response(status=204)


class AdCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser]

    def post(self, request):
        # Gate backend: solo usuarios verificados y con pago confirmado pueden crear anuncios
        profile, _ = Profile.objects.get_or_create(user=request.user)
        if not profile.document_type:
            return Response({"detail": "Debes completar el paso 2 del registro (documento)."}, status=403)
        if not profile.is_documents_verified:
            return Response({"detail": "Tu documento está en revisión por el administrador."}, status=403)
        if not profile.payment_confirmed:
            return Response({"detail": "Tu pago no está confirmado aún."}, status=403)

        data = {
            "continent": request.data.get("continent"),
            "country": request.data.get("country"),
            "city": request.data.get("city"),
            "is_active": bool(request.data.get("is_active", True)),
            "summary": request.data.get("summary", ""),
        }
        if not data["continent"] or not data["country"] or not data["city"]:
            return Response({"detail": "continent, country y city son requeridos"}, status=400)
        ad = Ad.objects.create(user=request.user, **data)
        return Response(AdSerializer(ad).data, status=201)


class MyAdsListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        ads = Ad.objects.filter(user=request.user).order_by("-created_at")
        return Response(AdSerializer(ads, many=True).data)


class AdsPublicListView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        qs = Ad.objects.filter(
            is_active=True,
            user__profile__is_documents_verified=True,
            user__profile__payment_confirmed=True,
        )
        continent = request.query_params.get("continent")
        country = request.query_params.get("country")
        city = request.query_params.get("city")
        if continent:
            qs = qs.filter(continent__iexact=continent)
        if country:
            qs = qs.filter(country__iexact=country)
        if city:
            qs = qs.filter(city__iexact=city)
        qs = qs.order_by("-created_at")
        return Response(AdSerializer(qs, many=True).data)

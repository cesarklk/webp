from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import serializers
from .models import Profile, ProfilePhoto, Ad


class RegisterStep1Serializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    email = serializers.EmailField()

    class Meta:
        model = User
        fields = ("username", "email", "password")

    def validate_username(self, v):
        if User.objects.filter(username__iexact=v).exists():
            raise serializers.ValidationError("Ya existe un usuario con ese nombre")
        return v

    def validate_email(self, v):
        if User.objects.filter(email__iexact=v).exists():
            raise serializers.ValidationError("Ya existe un usuario con ese email")
        return v

    @transaction.atomic
    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = (
            "age",
            "nationality",
            "city",
            "description",
        )


class ProfilePhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProfilePhoto
        fields = ("id", "image", "created_at")
        read_only_fields = ("id", "created_at")


class AdSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Ad
        fields = (
            "id",
            "username",
            "created_at",
            "continent",
            "country",
            "city",
            "is_active",
            "summary",
        )
        read_only_fields = ("id", "created_at")

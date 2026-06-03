from django.contrib.auth import get_user_model
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    displayName = serializers.CharField(source="display_name")

    class Meta:
        model = get_user_model()
        fields = ("id", "email", "displayName")


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=6, max_length=120, write_only=True)
    displayName = serializers.CharField(max_length=80, source="display_name")

    def validate_email(self, value):
        email = value.strip().lower()
        User = get_user_model()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("Email is already registered")
        return email

    def create(self, validated_data):
        User = get_user_model()
        return User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            display_name=validated_data["display_name"].strip(),
        )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

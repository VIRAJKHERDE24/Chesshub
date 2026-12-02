from rest_framework import serializers
from .models import Register


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model  = Register
        fields = ['id', 'username', 'age', 'email', 'gender', 'image', 'password']

    def create(self, validated_data):
        return Register.objects.create_user(
            username = validated_data['username'],
            email    = validated_data.get('email', ''),
            age      = validated_data.get('age'),
            gender   = validated_data.get('gender', ''),
            image    = validated_data.get('image'),
            password = validated_data['password'],
        )


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model            = Register
        fields           = ['id', 'username', 'age', 'email', 'gender', 'image']
        read_only_fields = ['username', 'email']
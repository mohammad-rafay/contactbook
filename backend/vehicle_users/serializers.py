from rest_framework import serializers
from .models import Vehicle_User

class VehicleUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle_User
        fields = '__all__'
        read_only_fields = ['created_at']
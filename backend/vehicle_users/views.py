from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Vehicle_User
from .serializers import VehicleUserSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

# Create your views here.
class VehicleUserListCreateView(APIView):

    permission_classes = [IsAuthenticated]
    pagination_class = PageNumberPagination
    
    def get(self, request, pk=None):
        if pk:
            vehicle_user = Vehicle_User.objects.get(id=pk)
            serializer = VehicleUserSerializer(vehicle_user)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            search = request.query_params.get('search', '')
            ordering = request.query_params.get('ordering', '-created_at') 

            if search:
                vehicle_users = Vehicle_User.objects.filter(
                                Q(name__icontains=search) | 
                                Q(email__icontains=search)| 
                                Q(mobile_number__icontains=search) | 
                                Q(vehicle_number__icontains=search)
                            )
            else:
                vehicle_users = Vehicle_User.objects.all()

            vehicle_users = vehicle_users.order_by(ordering)
            paginator = self.pagination_class()
            paginated_vehicle_users = paginator.paginate_queryset(vehicle_users, request)
            serializer = VehicleUserSerializer(paginated_vehicle_users, many=True)
            return paginator.get_paginated_response(serializer.data)
    
    def post(self, request):
        serializer = VehicleUserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        vehicle_user = Vehicle_User.objects.get(id=pk)
        serializer = VehicleUserSerializer(vehicle_user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        try:
            vehicle_user = Vehicle_User.objects.get(id=pk)
            vehicle_user.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Vehicle_User.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
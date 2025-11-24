from django.urls import path
from .views import VehicleUserListCreateView

urlpatterns = [
    path('', VehicleUserListCreateView.as_view(), name='vehicle-user-list-create'),
    path('<int:pk>/', VehicleUserListCreateView.as_view(), name='vehicle-user-detail'),
]
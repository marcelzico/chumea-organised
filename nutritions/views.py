from rest_framework import viewsets, permissions

from .models import Allaitement, Alimentation
from .serializers import (
    AllaitementSerializer, AlimentationSerializer,
)


class AllaitementViewSet(viewsets.ModelViewSet):
    queryset = Allaitement.objects.select_related('patient').all()
    serializer_class = AllaitementSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'type_allaitement']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom']
    ordering_fields = ['created_at']


class AlimentationViewSet(viewsets.ModelViewSet):
    queryset = Alimentation.objects.select_related('patient').all()
    serializer_class = AlimentationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'conclusion', 'appetit']
    search_fields = ['patient__numero_patient', 'patient__nom', 'type_alimentation']
    ordering_fields = ['created_at']



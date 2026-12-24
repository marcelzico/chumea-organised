from rest_framework import viewsets, permissions

from .models import (
    Hopital, Service, Chambre, Materiel, 
    StatutLit, Module, Action, Unite, Lit
)
from .serializers import (
    HopitalSerializer, ServiceSerializer, ChambreSerializer, MaterielSerializer,
    StatutLitSerializer, UniteSerializer, LitSerializer,
    ModuleSerializer, ActionSerializer,
)


class BaseReferentielViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = []
    search_fields = []
    ordering_fields = ['created_at', 'updated_at']


class HopitalViewSet(BaseReferentielViewSet):
    queryset = Hopital.objects.all()
    serializer_class = HopitalSerializer
    search_fields = ['code', 'nom']


class ServiceViewSet(BaseReferentielViewSet):
    queryset = Service.objects.select_related('hopital')
    serializer_class = ServiceSerializer
    filterset_fields = ['hopital']
    search_fields = ['code', 'nom']


class ChambreViewSet(BaseReferentielViewSet):
    queryset = Chambre.objects.select_related('service')
    serializer_class = ChambreSerializer
    filterset_fields = ['service']
    search_fields = ['numero']


class MaterielViewSet(BaseReferentielViewSet):
    queryset = Materiel.objects.all()
    serializer_class = MaterielSerializer
    search_fields = ['code', 'nom']


class StatutLitViewSet(BaseReferentielViewSet):
    queryset = StatutLit.objects.all()
    serializer_class = StatutLitSerializer
    filterset_fields = ['statut']



class ModuleViewSet(BaseReferentielViewSet):
    queryset = Module.objects.all()
    serializer_class = ModuleSerializer
    search_fields = ['code', 'nom']


class ActionViewSet(BaseReferentielViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    search_fields = ['code', 'nom']
    

class UniteViewSet(BaseReferentielViewSet):
    queryset = Unite.objects.all()
    serializer_class = UniteSerializer
    search_fields = ['code', 'nom']
    

class LitViewSet(BaseReferentielViewSet):
    queryset = Lit.objects.all()
    serializer_class = LitSerializer
    search_fields = ['numero_lit', ]
    

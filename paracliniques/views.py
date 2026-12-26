"""
Vues DRF pour l'app actes.

ViewSets CRUD (14) + actions workflow :
- POST /api/actes/prescriptions-traitement/<id>/administrer/  (marque tous les items comme administrés + crée suivis)
- POST /api/actes/suivis/<id>/cocher/  (coche la prise)
- POST /api/actes/suivis/<id>/decocher/ (décoche la prise)
"""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone

from .filters import (
    ExamenItemAdmissionFilter, ExamenItemConsultationFilter,
    PrescriptionExamenAdmissionFilter, PrescriptionExamenConsultationFilter,
)
from .models import (
    ExamenItemAdmission, ExamenItemConsultation,
    ExamenItemResultatAdmission, ExamenItemResultatConsultation,
    PrelevementExamenAdmission, PrelevementExamenConsultation,
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
)
from .serializers import (
    ExamenItemAdmissionReadSerializer, ExamenItemAdmissionWriteSerializer,
    ExamenItemConsultationReadSerializer, ExamenItemConsultationWriteSerializer,
    ExamenItemResultatAdmissionSerializer, ExamenItemResultatConsultationSerializer,
    PrelevementExamenAdmissionSerializer, PrelevementExamenConsultationSerializer,
    PrescriptionExamenAdmissionReadSerializer, PrescriptionExamenAdmissionWriteSerializer,
    PrescriptionExamenConsultationReadSerializer, PrescriptionExamenConsultationWriteSerializer,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN CONSULTATION                          ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenConsultationViewSet(viewsets.ModelViewSet):
    queryset = PrescriptionExamenConsultation.objects.select_related(
        'patient', 'visite', 'service_destinataire',
    ).prefetch_related('items', 'prelevements').all()
    permission_classes = [IsAuthenticated]
    filterset_class = PrescriptionExamenConsultationFilter
    search_fields = [
        'patient__numero_patient', 'patient__nom', 'patient__prenom',
        'indication',
    ]
    ordering_fields = ['date_heure_prescription', 'created_at']
    ordering = ['-date_heure_prescription']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return PrescriptionExamenConsultationWriteSerializer
        return PrescriptionExamenConsultationReadSerializer

    def perform_create(self, serializer):
        serializer.save(id_prescripteur=self.request.user)


class ExamenItemConsultationViewSet(viewsets.ModelViewSet):
    queryset = ExamenItemConsultation.objects.select_related('prescription').all()
    permission_classes = [IsAuthenticated]
    filterset_class = ExamenItemConsultationFilter
    search_fields = ['nom', 'description']
    ordering = ['nom']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return ExamenItemConsultationWriteSerializer
        return ExamenItemConsultationReadSerializer


class PrelevementExamenConsultationViewSet(viewsets.ModelViewSet):
    queryset = PrelevementExamenConsultation.objects.select_related(
        'prescription', 'id_professionnel',
    ).all()
    serializer_class = PrelevementExamenConsultationSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-date_heure']

    def perform_create(self, serializer):
        serializer.save(id_professionnel=self.request.user)


class ExamenItemResultatConsultationViewSet(viewsets.ModelViewSet):
    queryset = ExamenItemResultatConsultation.objects.select_related(
        'examen_item', 'id_professionnel_validateur',
    ).all()
    serializer_class = ExamenItemResultatConsultationSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-date_resultat']

    def perform_update(self, serializer):
        serializer.save(id_professionnel_validateur=self.request.user,
                        date_validation=timezone.now())


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN ADMISSION                             ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenAdmissionViewSet(viewsets.ModelViewSet):
    queryset = PrescriptionExamenAdmission.objects.select_related(
        'patient', 'admission', 'service_destinataire',
    ).prefetch_related('items', 'prelevements').all()
    permission_classes = [IsAuthenticated]
    filterset_class = PrescriptionExamenAdmissionFilter
    search_fields = [
        'patient__numero_patient', 'patient__nom', 'patient__prenom',
        'indication',
    ]
    ordering_fields = ['date_heure_prescription', 'created_at']
    ordering = ['-date_heure_prescription']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return PrescriptionExamenAdmissionWriteSerializer
        return PrescriptionExamenAdmissionReadSerializer

    def perform_create(self, serializer):
        serializer.save(id_prescripteur=self.request.user)


class ExamenItemAdmissionViewSet(viewsets.ModelViewSet):
    queryset = ExamenItemAdmission.objects.select_related('prescription').all()
    permission_classes = [IsAuthenticated]
    filterset_class = ExamenItemAdmissionFilter
    search_fields = ['nom', 'description']
    ordering = ['nom']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return ExamenItemAdmissionWriteSerializer
        return ExamenItemAdmissionReadSerializer


class PrelevementExamenAdmissionViewSet(viewsets.ModelViewSet):
    queryset = PrelevementExamenAdmission.objects.select_related(
        'prescription', 'id_professionnel',
    ).all()
    serializer_class = PrelevementExamenAdmissionSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-date_heure']

    def perform_create(self, serializer):
        serializer.save(id_professionnel=self.request.user)


class ExamenItemResultatAdmissionViewSet(viewsets.ModelViewSet):
    queryset = ExamenItemResultatAdmission.objects.select_related(
        'examen_item', 'id_professionnel_validateur',
    ).all()
    serializer_class = ExamenItemResultatAdmissionSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-date_resultat']

    def perform_update(self, serializer):
        serializer.save(id_professionnel_validateur=self.request.user,
                        date_validation=timezone.now())


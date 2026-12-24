from django.shortcuts import render

# Create your views here.
"""
Serializers DRF pour l'app parcours.

Convention :
- `*ReadSerializer` : lecture (objets imbriqués légers, `id` + libellé).
- `*WriteSerializer` : écriture (accepte les UUID en entrée).
- `*WorkflowSerializer` : pour les actions (`clore`, `valider`, etc.).

ViewSets CRUD (8) + actions workflow :
- POST /api/parcours/episodes/<id>/clore/
- POST /api/parcours/admissions/<id>/valider/
- POST /api/parcours/hospitalisations/<id>/sortir/
"""
from rest_framework import serializers

from etablissements.models import Chambre

from .models import (
    Deces, Hospitalisation,
    MouvementPatient, Sortie,
)

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .filters import (
    DecesFilter, 
    HospitalisationFilter, MouvementPatientFilter,
    SortieFilter,
)
from .models import (
    Admission, Deces, EpisodeATU, Hospitalisation,
    Lit, MouvementPatient, Sortie, Unite,
)
from .serializers import (
    DecesReadSerializer, DecesWriteSerializer,
    HospitalisationReadSerializer, HospitalisationWriteSerializer,
    MouvementPatientSerializer,
    SortieReadSerializer, SortieWriteSerializer,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION                                           ║
# ╚════════════════════════════════════════════════════════════╝

class HospitalisationReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    service_nom = serializers.CharField(source='service.nom', read_only=True, allow_null=True)
    unite_nom = serializers.CharField(source='unite.nom', read_only=True, allow_null=True)
    chambre_numero = serializers.CharField(source='chambre.numero', read_only=True, allow_null=True)
    lit_numero = serializers.CharField(source='lit.numero_lit', read_only=True, allow_null=True)
    est_active = serializers.BooleanField(read_only=True)
    duree_sejour = serializers.DurationField(read_only=True)

    class Meta:
        model = Hospitalisation
        fields = [
            'id', 'admission', 'patient', 'patient_numero', 'patient_nom_complet',
            'date_heure_entree',
            'service', 'service_nom', 'unite', 'unite_nom',
            'chambre', 'chambre_numero', 'lit', 'lit_numero',
            'motif_hospitalisation', 'diagnostic_admission',
            'id_medecin_responsable', 'id_utilisateur_validateur',
            'date_heure_sortie', 'est_active', 'duree_sejour',
            'created_at', 'updated_at',
        ]


class HospitalisationWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospitalisation
        fields = [
            'admission', 'patient', 'date_heure_entree',
            'service', 'unite', 'chambre', 'lit',
            'motif_hospitalisation', 'diagnostic_admission',
            'id_medecin_responsable', 'id_utilisateur_validateur',
        ]


class HospitalisationWorkflowSerializer(serializers.Serializer):
    """Serializer pour POST /hospitalisations/<id>/sortir/."""
    pass


# ╔════════════════════════════════════════════════════════════╗
# ║  LIT                                                       ║
# ╚════════════════════════════════════════════════════════════╝

class LitReadSerializer(serializers.ModelSerializer):
    service_nom = serializers.CharField(source='service.nom', read_only=True)
    chambre_numero = serializers.CharField(source='chambre.numero', read_only=True, allow_null=True)
    statut_libelle = serializers.CharField(source='statut.libelle', read_only=True, allow_null=True)
    statut_code = serializers.CharField(source='statut.code', read_only=True, allow_null=True)
    est_occupe = serializers.BooleanField(read_only=True)
    patient_affecte_numero = serializers.SerializerMethodField()

    class Meta:
        model = Lit
        fields = [
            'id', 'service', 'service_nom',
            'chambre', 'chambre_numero',
            'numero_lit',
            'statut', 'statut_libelle', 'statut_code',
            'est_occupe', 'patient_affecte_numero',
            'created_at', 'updated_at',
        ]

    def get_patient_affecte_numero(self, obj):
        p = obj.patient_affecte
        return p.numero_patient if p else None


class LitWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lit
        fields = ['service', 'chambre', 'numero_lit', 'statut']


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT                                         ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatientSerializer(serializers.ModelSerializer):
    type_mouvement_display = serializers.CharField(source='get_type_mouvement_display', read_only=True)
    ancien_service_nom = serializers.CharField(source='ancien_service.nom', read_only=True, allow_null=True)
    nouveau_service_nom = serializers.CharField(source='nouveau_service.nom', read_only=True, allow_null=True)
    ancienne_unite_nom = serializers.CharField(source='ancienne_unite.nom', read_only=True, allow_null=True)
    nouvelle_unite_nom = serializers.CharField(source='nouvelle_unite.nom', read_only=True, allow_null=True)
    ancien_lit_numero = serializers.CharField(source='ancien_lit.numero_lit', read_only=True, allow_null=True)
    nouveau_lit_numero = serializers.CharField(source='nouveau_lit.numero_lit', read_only=True, allow_null=True)

    class Meta:
        model = MouvementPatient
        fields = [
            'id', 'hospitalisation', 'type_mouvement', 'type_mouvement_display',
            'ancien_service', 'ancien_service_nom',
            'ancienne_unite', 'ancienne_unite_nom',
            'ancienne_chambre', 'ancien_lit', 'ancien_lit_numero',
            'nouveau_service', 'nouveau_service_nom',
            'nouvelle_unite', 'nouvelle_unite_nom',
            'nouvelle_chambre', 'nouveau_lit', 'nouveau_lit_numero',
            'motif', 'date_heure', 'id_utilisateur',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class SortieReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_sortie_display = serializers.CharField(source='get_type_sortie_display', read_only=True)
    service_destinataire_nom = serializers.CharField(source='service_destinataire.nom', read_only=True, allow_null=True)

    class Meta:
        model = Sortie
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'hospitalisation', 'admission',
            'type_sortie', 'type_sortie_display',
            'motif', 'note', 'diagnostic',
            'date_heure',
            'id_medecin', 'engagement',
            'service_destinataire', 'service_destinataire_nom',
            'document',
            'created_at', 'updated_at',
        ]


class SortieWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sortie
        fields = [
            'patient', 'hospitalisation', 'admission',
            'type_sortie', 'motif', 'note', 'diagnostic',
            'date_heure', 'id_medecin', 'engagement',
            'service_destinataire', 'document',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS                                                     ║
# ╚════════════════════════════════════════════════════════════╝

class DecesReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_cause_display = serializers.CharField(source='get_type_cause_display', read_only=True)
    manoeuvres_choisies_display = serializers.SerializerMethodField()

    class Meta:
        model = Deces
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'episode_atu', 'hospitalisation',
            'date_heure_deces',
            'cause_directe', 'cause_initiale', 'cause_associee',
            'type_cause', 'type_cause_display',
            'manoeuvres_reanimation', 'manoeuvres_choisies', 'manoeuvres_choisies_display',
            'duree_reanimation',
            'autopsie_demandee', 'autopsie_realisee', 'certificat_etabli',
            'id_medecin_constat', 'id_medecin_certificateur',
            'observations', 'enregistrement',
            'created_at', 'updated_at',
        ]

    def get_manoeuvres_choisies_display(self, obj):
        from .constants import MANOEUVRE_REANIMATION_CHOICES
        mapping = dict(MANOEUVRE_REANIMATION_CHOICES)
        return [mapping.get(code, code) for code in (obj.manoeuvres_choisies or [])]


class DecesWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deces
        fields = [
            'patient', 'episode_atu', 'hospitalisation',
            'date_heure_deces',
            'cause_directe', 'cause_initiale', 'cause_associee', 'type_cause',
            'manoeuvres_reanimation', 'manoeuvres_choisies', 'duree_reanimation',
            'autopsie_demandee', 'autopsie_realisee', 'certificat_etabli',
            'id_medecin_constat', 'id_medecin_certificateur',
            'observations', 'enregistrement',
        ]

    def validate(self, attrs):
        episode = attrs.get('episode_atu')
        hosp = attrs.get('hospitalisation')
        if not episode and not hosp:
            raise serializers.ValidationError(
                "Un décès doit être lié à un épisode ATU ou à une hospitalisation."
            )
        return attrs


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION                                           ║
# ╚════════════════════════════════════════════════════════════╝

class HospitalisationViewSet(viewsets.ModelViewSet):
    queryset = Hospitalisation.objects.select_related(
        'patient', 'admission', 'service', 'unite', 'chambre', 'lit',
    ).all()
    permission_classes = [IsAuthenticated]
    filterset_class = HospitalisationFilter
    search_fields = [
        'patient__numero_patient', 'patient__nom', 'patient__prenom',
        'admission__numero_admission',
    ]
    ordering_fields = ['date_heure_entree', 'date_heure_sortie', 'created_at']
    ordering = ['-date_heure_entree']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return HospitalisationWriteSerializer
        return HospitalisationReadSerializer

    def perform_create(self, serializer):
        serializer.save(id_utilisateur_validateur=self.request.user)

    @action(detail=True, methods=['post'], url_path='sortir')
    def sortir(self, request, pk=None):
        hosp = self.get_object()
        if hosp.date_heure_sortie is not None:
            return Response(
                {'detail': 'Hospitalisation déjà clôturée.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        hosp.sortir(utilisateur=request.user)
        return Response(HospitalisationReadSerializer(hosp).data)


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT                                         ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatientViewSet(viewsets.ModelViewSet):
    queryset = MouvementPatient.objects.select_related(
        'hospitalisation', 'ancien_service', 'nouveau_service',
        'ancienne_unite', 'nouvelle_unite',
        'ancien_lit', 'nouveau_lit',
    ).all()
    serializer_class = MouvementPatientSerializer
    permission_classes = [IsAuthenticated]
    filterset_class = MouvementPatientFilter
    ordering_fields = ['date_heure', 'created_at']
    ordering = ['-date_heure']

    def perform_create(self, serializer):
        serializer.save(id_utilisateur=self.request.user)


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class SortieViewSet(viewsets.ModelViewSet):
    queryset = Sortie.objects.select_related(
        'patient', 'hospitalisation', 'admission', 'service_destinataire',
    ).all()
    permission_classes = [IsAuthenticated]
    filterset_class = SortieFilter
    search_fields = ['patient__numero_patient', 'patient__nom', 'diagnostic']
    ordering_fields = ['date_heure', 'created_at']
    ordering = ['-date_heure']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return SortieWriteSerializer
        return SortieReadSerializer

    def perform_create(self, serializer):
        serializer.save()


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS                                                     ║
# ╚════════════════════════════════════════════════════════════╝

class DecesViewSet(viewsets.ModelViewSet):
    queryset = Deces.objects.select_related(
        'patient', 'episode_atu', 'hospitalisation',
    ).all()
    permission_classes = [IsAuthenticated]
    filterset_class = DecesFilter
    search_fields = [
        'patient__numero_patient', 'patient__nom',
        'cause_directe', 'cause_initiale',
    ]
    ordering_fields = ['date_heure_deces', 'created_at']
    ordering = ['-date_heure_deces']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return DecesWriteSerializer
        return DecesReadSerializer




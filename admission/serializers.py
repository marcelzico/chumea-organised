"""
Serializers DRF pour l'app parcours.

Convention :
- `*ReadSerializer` : lecture (objets imbriqués légers, `id` + libellé).
- `*WriteSerializer` : écriture (accepte les UUID en entrée).
- `*WorkflowSerializer` : pour les actions (`clore`, `valider`, etc.).
"""
from rest_framework import serializers

from etablissements.models import Unite

from .models import (
    Admission, EpisodeATU
)


# ╔════════════════════════════════════════════════════════════╗
# ║  EPISODE ATU                                               ║
# ╚════════════════════════════════════════════════════════════╝

class EpisodeATUReadSerializer(serializers.ModelSerializer):
    patient_id = serializers.UUIDField(source='visite.patient.pk', read_only=True, allow_null=True)
    patient_numero = serializers.CharField(source='visite.patient.numero_patient', read_only=True, allow_null=True)
    patient_nom_complet = serializers.SerializerMethodField()
    mode_arrivee_display = serializers.CharField(source='get_mode_arrivee_display', read_only=True)
    triage_display = serializers.CharField(source='get_triage_display', read_only=True)
    statut_episode_display = serializers.CharField(source='get_statut_episode_display', read_only=True)
    decision_display = serializers.CharField(source='get_decision_display', read_only=True)
    duree_calcul_automatique = serializers.DurationField(read_only=True)

    class Meta:
        model = EpisodeATU
        fields = [
            'id', 'visite', 'patient_id', 'patient_numero', 'patient_nom_complet',
            'patient_anonyme',
            'date_heure_arrivee', 'mode_arrivee', 'mode_arrivee_display',
            'triage', 'triage_display',
            'statut_episode', 'statut_episode_display',
            'date_heure_cloture', 'duree', 'duree_calcul_automatique',
            'raison', 'action', 'decision', 'decision_display',
            'cree_par', 'enregistrement',
            'created_at', 'updated_at',
        ]

    def get_patient_nom_complet(self, obj):
        return obj.patient.nom_complet if obj.patient else None


class EpisodeATUWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = EpisodeATU
        fields = [
            'visite', 'patient_anonyme',
            'date_heure_arrivee', 'mode_arrivee', 'triage',
            'statut_episode', 'duree', 'raison', 'action', 'decision',
            'enregistrement',
        ]

    def validate(self, attrs):
        patient_anonyme = attrs.get('patient_anonyme', False)
        visite = attrs.get('visite')
        if not patient_anonyme and not visite:
            raise serializers.ValidationError(
                "Renseignez une visite OU cochez patient_anonyme."
            )
        return attrs


class EpisodeATUWorkflowSerializer(serializers.Serializer):
    """Serializer pour POST /episodes/<id>/clore/."""
    pass  # aucune donnée requise


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class AdmissionReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    service_nom = serializers.CharField(source='service.nom', read_only=True, allow_null=True)
    unite_nom = serializers.CharField(source='unite.nom', read_only=True, allow_null=True)
    type_admission_display = serializers.CharField(source='get_type_admission_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    visite_id = serializers.UUIDField(source='visite.pk', read_only=True, allow_null=True)

    class Meta:
        model = Admission
        fields = [
            'id', 'numero_admission',
            'patient', 'patient_numero', 'patient_nom_complet',
            'episode_atu', 'visite_id',
            'diagnostic_initial',
            'date_heure_admission', 'date_heure_validation',
            'service', 'service_nom', 'unite', 'unite_nom',
            'motif_admission', 'type_admission', 'type_admission_display',
            'statut', 'statut_display',
            'id_utilisateur_enregistreur', 'id_utilisateur_validateur',
            'id_medecin_demandeur',
            'created_at', 'updated_at',
        ]


class AdmissionWriteSerializer(serializers.ModelSerializer):
    numero_admission = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Admission
        fields = [
            'numero_admission', 'patient', 'episode_atu',
            'diagnostic_initial', 'date_heure_admission',
            'service', 'unite', 'motif_admission',
            'type_admission', 'statut',
            'id_utilisateur_enregistreur', 'id_medecin_demandeur',
        ]


class AdmissionWorkflowSerializer(serializers.Serializer):
    """Serializer pour POST /admissions/<id>/valider/."""
    pass


"""
Serializers DRF pour l'app parcours.

Convention :
- `*ReadSerializer` : lecture (objets imbriqués légers, `id` + libellé).
- `*WriteSerializer` : écriture (accepte les UUID en entrée).
- `*WorkflowSerializer` : pour les actions (`clore`, `valider`, etc.).
"""
from rest_framework import serializers

from .models import (
    Deces, Hospitalisation,
    MouvementPatient, Sortie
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



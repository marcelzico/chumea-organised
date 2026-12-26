"""
Serializers DRF pour l'app actes.

14 modèles → 14 serializers (Read + Write pour les modèles principaux).
"""
from rest_framework import serializers

from .models import (
    PrescriptionTraitement, Protocole, ProtocoleItem,
    SuiviTraitement, TraitementItemInstance, TraitementItemTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION TRAITEMENT                                   ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionTraitementReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_ajustement_display = serializers.CharField(
        source='get_type_ajustement_display', read_only=True,
    )
    protocole_source_nom = serializers.CharField(
        source='protocole_source.nom', read_only=True, allow_null=True,
    )
    items = TraitementItemInstanceSerializer(many=True, read_only=True)

    class Meta:
        model = PrescriptionTraitement
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'visite', 'episode_atu', 'admission', 'hospitalisation',
            'version', 'type_ajustement', 'type_ajustement_display',
            'motif_ajustement', 'date_heure',
            'id_prescripteur', 'indication', 'notes_cliniques',
            'protocole_source', 'protocole_source_nom',
            'items',
            'created_at', 'updated_at',
        ]


class PrescriptionTraitementWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionTraitement
        fields = [
            'patient', 'visite', 'episode_atu', 'admission', 'hospitalisation',
            'version', 'type_ajustement', 'motif_ajustement',
            'date_heure', 'id_prescripteur',
            'indication', 'notes_cliniques', 'protocole_source',
        ]

    def validate(self, attrs):
        contextes = [attrs.get('visite'), attrs.get('episode_atu'),
                     attrs.get('admission'), attrs.get('hospitalisation')]
        if sum(1 for c in contextes if c) == 0:
            raise serializers.ValidationError(
                "Renseigner au moins un contexte (visite, ATU, admission ou hospitalisation)."
            )
        return attrs


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT TEMPLATE                                       ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemTemplateSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    forme_galenique_display = serializers.CharField(
        source='get_forme_galenique_display', read_only=True,
    )
    categorie_display = serializers.CharField(source='get_categorie_display', read_only=True)

    class Meta:
        model = TraitementItemTemplate
        fields = [
            'id', 'nom', 'type', 'type_display',
            'forme_galenique', 'forme_galenique_display',
            'dosage', 'administration_route', 'frequence_code', 'frequence',
            'duree', 'instructions',
            'categorie', 'categorie_display',
            'version', 'est_actif', 'est_par_defaut',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  PROTOCOLE                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class ProtocoleItemSerializer(serializers.ModelSerializer):
    template_nom = serializers.CharField(source='template.nom', read_only=True)

    class Meta:
        model = ProtocoleItem
        fields = ['id', 'protocole', 'template', 'template_nom', 'ordre', 'ajustable']


class ProtocoleSerializer(serializers.ModelSerializer):
    categorie_display = serializers.CharField(source='get_categorie_display', read_only=True)
    items = ProtocoleItemSerializer(many=True, read_only=True)

    class Meta:
        model = Protocole
        fields = [
            'id', 'nom', 'description', 'categorie', 'categorie_display',
            'est_actif', 'items',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT INSTANCE                                       ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemInstanceSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    template_source_nom = serializers.CharField(
        source='template_source.nom', read_only=True, allow_null=True,
    )

    class Meta:
        model = TraitementItemInstance
        fields = [
            'id', 'prescription', 'template_source', 'template_source_nom',
            'type', 'type_display', 'nom', 'forme_galenique', 'dosage',
            'administration_route', 'frequence_code', 'frequence',
            'duree', 'quantite',
            'date_debut', 'date_fin', 'instructions',
            'symptomatique', 'etiologique',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI TRAITEMENT                                          ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviTraitementSerializer(serializers.ModelSerializer):
    type_suivi_display = serializers.CharField(
        source='get_type_suivi_display', read_only=True,
    )
    item_nom = serializers.CharField(source='item_instance.nom', read_only=True)

    class Meta:
        model = SuiviTraitement
        fields = [
            'id', 'item_instance', 'item_nom',
            'type_suivi', 'type_suivi_display',
            'date_heure_prevue', 'date_heure_effective',
            'pris', 'id_professionnel', 'notes', 'effet_indesirable',
            'created_at', 'updated_at',
        ]


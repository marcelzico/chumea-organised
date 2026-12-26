"""
Serializers DRF pour l'app actes.

14 modèles → 14 serializers (Read + Write pour les modèles principaux).
"""
from rest_framework import serializers

from .models import (
    ExamenItemAdmission, ExamenItemConsultation,
    ExamenItemResultatAdmission, ExamenItemResultatConsultation,
    PrelevementExamenAdmission, PrelevementExamenConsultation,
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN CONSULTATION                          ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenConsultationReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_examen_display = serializers.CharField(source='get_type_examen_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    service_destinataire_nom = serializers.CharField(
        source='service_destinataire.nom', read_only=True, allow_null=True,
    )
    items = ExamenItemConsultationReadSerializer(many=True, read_only=True)

    class Meta:
        model = PrescriptionExamenConsultation
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'visite', 'episode_atu',
            'type_examen', 'type_examen_display',
            'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire', 'service_destinataire_nom',
            'statut', 'statut_display', 'urgent', 'livre', 'document_associe',
            'items',
            'created_at', 'updated_at',
        ]


class PrescriptionExamenConsultationWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionExamenConsultation
        fields = [
            'patient', 'visite', 'episode_atu',
            'type_examen', 'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire',
            'statut', 'urgent', 'livre', 'document_associe',
        ]

    def validate(self, attrs):
        visite = attrs.get('visite')
        episode_atu = attrs.get('episode_atu')
        patient = attrs.get('patient')
        if visite and patient and visite.patient_id != patient.pk:
            raise serializers.ValidationError("La visite ne correspond pas au patient.")
        if episode_atu and visite and episode_atu.visite_id != visite.pk:
            raise serializers.ValidationError("L'épisode ATU ne correspond pas à la visite.")
        return attrs


class ExamenItemConsultationReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenItemConsultation
        fields = ['id', 'prescription', 'nom', 'description']


class ExamenItemConsultationWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenItemConsultation
        fields = ['prescription', 'nom', 'description']


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN ADMISSION                             ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenAdmissionReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_examen_display = serializers.CharField(source='get_type_examen_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    admission_numero = serializers.CharField(source='admission.numero_admission', read_only=True)
    service_destinataire_nom = serializers.CharField(
        source='service_destinataire.nom', read_only=True, allow_null=True,
    )
    items = ExamenItemAdmissionReadSerializer(many=True, read_only=True)

    class Meta:
        model = PrescriptionExamenAdmission
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'admission', 'admission_numero', 'hospitalisation',
            'type_examen', 'type_examen_display',
            'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire', 'service_destinataire_nom',
            'statut', 'statut_display', 'urgent', 'livre', 'document_associe',
            'items',
            'created_at', 'updated_at',
        ]


class PrescriptionExamenAdmissionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionExamenAdmission
        fields = [
            'patient', 'admission', 'hospitalisation',
            'type_examen', 'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire',
            'statut', 'urgent', 'livre', 'document_associe',
        ]

    def validate(self, attrs):
        admission = attrs.get('admission')
        hospitalisation = attrs.get('hospitalisation')
        patient = attrs.get('patient')
        if admission and patient and admission.patient_id != patient.pk:
            raise serializers.ValidationError("L'admission ne correspond pas au patient.")
        if hospitalisation and admission and hospitalisation.admission_id != admission.pk:
            raise serializers.ValidationError("L'hospitalisation ne correspond pas à l'admission.")
        return attrs


class ExamenItemAdmissionReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenItemAdmission
        fields = ['id', 'prescription', 'nom', 'description']


class ExamenItemAdmissionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenItemAdmission
        fields = ['prescription', 'nom', 'description']


# ╔════════════════════════════════════════════════════════════╗
# ║  RÉSULTATS                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class ExamenItemResultatConsultationSerializer(serializers.ModelSerializer):
    interpretation_display = serializers.CharField(
        source='get_interpretation_display', read_only=True,
    )

    class Meta:
        model = ExamenItemResultatConsultation
        fields = [
            'id', 'examen_item', 'valeur', 'valeurs_reference',
            'interpretation', 'interpretation_display',
            'conclusion', 'date_resultat', 'resultat_provisoire',
            'id_professionnel_validateur', 'date_validation',
            'document_associe',
            'created_at', 'updated_at',
        ]


class ExamenItemResultatAdmissionSerializer(serializers.ModelSerializer):
    interpretation_display = serializers.CharField(
        source='get_interpretation_display', read_only=True,
    )

    class Meta:
        model = ExamenItemResultatAdmission
        fields = [
            'id', 'examen_item', 'valeur', 'valeurs_reference',
            'interpretation', 'interpretation_display',
            'conclusion', 'date_resultat', 'resultat_provisoire',
            'id_professionnel_validateur', 'date_validation',
            'document_associe',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  PRÉLÈVEMENTS                                              ║
# ╚════════════════════════════════════════════════════════════╝

class PrelevementExamenConsultationSerializer(serializers.ModelSerializer):
    type_prelevement_display = serializers.CharField(
        source='get_type_prelevement_display', read_only=True,
    )

    class Meta:
        model = PrelevementExamenConsultation
        fields = [
            'id', 'prescription', 'type_prelevement', 'type_prelevement_display',
            'date_heure', 'id_professionnel', 'notes',
            'created_at', 'updated_at',
        ]


class PrelevementExamenAdmissionSerializer(serializers.ModelSerializer):
    type_prelevement_display = serializers.CharField(
        source='get_type_prelevement_display', read_only=True,
    )

    class Meta:
        model = PrelevementExamenAdmission
        fields = [
            'id', 'prescription', 'type_prelevement', 'type_prelevement_display',
            'date_heure', 'id_professionnel', 'notes',
            'created_at', 'updated_at',
        ]

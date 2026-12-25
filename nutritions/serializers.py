from rest_framework import serializers

from .models import Allaitement, Alimentation

class AllaitementSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)

    class Meta:
        model = Allaitement
        fields = (
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'type_allaitement', 'age_allaitement_maternel_exclusif',
            'frequence_allaitement', 'age_diversification',
            'aliment_diversification', 'age_sevrage', 'remarque',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class AlimentationSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)

    class Meta:
        model = Alimentation
        fields = (
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'type_alimentation', 'aliments', 'description',
            'frequence', 'appetit', 'conclusion',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


    
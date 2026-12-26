"""
Filtres DRF pour l'app actes.
"""
import django_filters

from .models import (
    ExamenItemAdmission, ExamenItemConsultation,
    ExamenItemResultatAdmission, ExamenItemResultatConsultation,
    PrelevementExamenAdmission, PrelevementExamenConsultation,
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
)


class PrescriptionExamenConsultationFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(
        field_name='patient__numero_patient', lookup_expr='icontains',
    )
    visite = django_filters.UUIDFilter()
    episode_atu = django_filters.UUIDFilter()
    type_examen = django_filters.CharFilter()
    statut = django_filters.CharFilter()
    urgent = django_filters.BooleanFilter()
    livre = django_filters.BooleanFilter()
    date_min = django_filters.DateTimeFilter(field_name='date_heure_prescription', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_heure_prescription', lookup_expr='lte')

    class Meta:
        model = PrescriptionExamenConsultation
        fields = ['patient', 'visite', 'episode_atu', 'type_examen',
                  'statut', 'urgent', 'livre']


class PrescriptionExamenAdmissionFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(
        field_name='patient__numero_patient', lookup_expr='icontains',
    )
    admission = django_filters.UUIDFilter()
    hospitalisation = django_filters.UUIDFilter()
    type_examen = django_filters.CharFilter()
    statut = django_filters.CharFilter()
    urgent = django_filters.BooleanFilter()
    livre = django_filters.BooleanFilter()
    date_min = django_filters.DateTimeFilter(field_name='date_heure_prescription', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_heure_prescription', lookup_expr='lte')

    class Meta:
        model = PrescriptionExamenAdmission
        fields = ['patient', 'admission', 'hospitalisation', 'type_examen',
                  'statut', 'urgent', 'livre']


class ExamenItemConsultationFilter(django_filters.FilterSet):
    prescription = django_filters.UUIDFilter()

    class Meta:
        model = ExamenItemConsultation
        fields = ['prescription']


class ExamenItemAdmissionFilter(django_filters.FilterSet):
    prescription = django_filters.UUIDFilter()

    class Meta:
        model = ExamenItemAdmission
        fields = ['prescription']


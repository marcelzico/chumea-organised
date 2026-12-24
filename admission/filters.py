"""
Filtres DRF pour l'app parcours.
Utilise django-filter pour des filtres expressifs (patient, statut, service, dates).
"""
import django_filters

from .models import (
    Admission, EpisodeATU
)

class EpisodeATUFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter(field_name='visite__patient__pk')
    patient_numero = django_filters.CharFilter(field_name='visite__patient__numero_patient', lookup_expr='icontains')
    statut = django_filters.ChoiceFilter(choices=[(c[0], c[0]) for c in __import__('parcours.constants', fromlist=['STATUT_EPISODE_CHOICES']).STATUT_EPISODE_CHOICES])
    triage = django_filters.CharFilter()
    date_arrivee_min = django_filters.DateTimeFilter(field_name='date_heure_arrivee', lookup_expr='gte')
    date_arrivee_max = django_filters.DateTimeFilter(field_name='date_heure_arrivee', lookup_expr='lte')
    patient_anonyme = django_filters.BooleanFilter()
    decision = django_filters.CharFilter()

    class Meta:
        model = EpisodeATU
        fields = ['patient', 'patient_numero', 'statut', 'triage', 'patient_anonyme', 'decision']


class AdmissionFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(field_name='patient__numero_patient', lookup_expr='icontains')
    statut = django_filters.CharFilter()
    type_admission = django_filters.CharFilter()
    service = django_filters.UUIDFilter()
    service_code = django_filters.CharFilter(field_name='service__code')
    date_admission_min = django_filters.DateTimeFilter(field_name='date_heure_admission', lookup_expr='gte')
    date_admission_max = django_filters.DateTimeFilter(field_name='date_heure_admission', lookup_expr='lte')

    class Meta:
        model = Admission
        fields = ['patient', 'statut', 'type_admission', 'service']


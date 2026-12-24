"""
Filtres DRF pour l'app parcours.
Utilise django-filter pour des filtres expressifs (patient, statut, service, dates).
"""
import django_filters

from .models import (
    Deces, Hospitalisation,
    MouvementPatient, Sortie
)


class HospitalisationFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(field_name='patient__numero_patient', lookup_expr='icontains')
    service = django_filters.UUIDFilter()
    service_code = django_filters.CharFilter(field_name='service__code')
    active = django_filters.BooleanFilter(method='filter_active')

    def filter_active(self, queryset, name, value):
        if value is True:
            return queryset.filter(date_heure_sortie__isnull=True)
        if value is False:
            return queryset.filter(date_heure_sortie__isnull=False)
        return queryset

    class Meta:
        model = Hospitalisation
        fields = ['patient', 'service', 'active']


class MouvementPatientFilter(django_filters.FilterSet):
    hospitalisation = django_filters.UUIDFilter()
    type_mouvement = django_filters.CharFilter()
    active = django_filters.BooleanFilter(method='filter_active')

    def filter_active(self, queryset, name, value):
        if value is True:
            return queryset.filter(hospitalisation__date_heure_sortie__isnull=True)
        return queryset

    class Meta:
        model = MouvementPatient
        fields = ['hospitalisation', 'type_mouvement']


class SortieFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(field_name='patient__numero_patient', lookup_expr='icontains')
    type_sortie = django_filters.CharFilter()
    date_min = django_filters.DateTimeFilter(field_name='date_heure', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_heure', lookup_expr='lte')

    class Meta:
        model = Sortie
        fields = ['patient', 'type_sortie']


class DecesFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(field_name='patient__numero_patient', lookup_expr='icontains')
    type_cause = django_filters.CharFilter()
    certificat_etabli = django_filters.BooleanFilter()
    date_min = django_filters.DateTimeFilter(field_name='date_heure_deces', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_heure_deces', lookup_expr='lte')

    class Meta:
        model = Deces
        fields = ['patient', 'type_cause', 'certificat_etabli']


        
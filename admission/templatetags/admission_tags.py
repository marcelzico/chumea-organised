"""
Template tags M10 — parcours.
Permet de charger les données parcours à la volée dans un template (ex. onglet
de la fiche patient) sans modifier la vue PatientDetailView du socle.
"""
from django import template
from django.urls import reverse

from ..models import Admission, EpisodeATU

register = template.Library()


@register.inclusion_tag(
    'patients/partials_patient/_onglet_parcours.html',
    takes_context=True,
)
def onglet_parcours(context, patient, limite=5):
    """
    Aperçu du parcours d'un patient — utilisé dans l'onglet « Parcours » de
    la fiche patient.

    Paramètres :
    - patient : instance Patient
    - limite : nombre max d'items par catégorie (défaut 5)
    """
    return {
        'patient': patient,
        'user': context.get('user'),
        'episodes': EpisodeATU.objects.filter(
            visite__patient=patient
        ).order_by('-date_heure_arrivee')[:limite],
        'admissions_actives': Admission.objects.filter(
            patient=patient, statut__in=['brouillon', 'en_attente']
        ).order_by('-date_heure_admission')[:limite],
        'nb_episodes': EpisodeATU.objects.filter(visite__patient=patient).count(),
        'nb_admissions': Admission.objects.filter(patient=patient).count(),
    }


@register.simple_tag
def url_parcours_patient(nom, patient, *args):
    """
    Raccourci pour générer une URL parcours_patient_web:* scopée patient.
    Usage : {% url_parcours_patient 'atu_create' patient %}
    """
    return reverse(f'parcours_patient_web:{nom}', args=[patient.pk, *args])



"""
Formulaires M10 — parcours (contexte patient).

Ces formulaires sont utilisés dans la fiche patient (`views_patient.py`).
Le patient est passé en paramètre `patient=` à l'instanciation, et ses
objets (visites, admissions, hospitalisations) sont filtrés en conséquence.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from etablissements.models import Chambre, Service
from consultations.models import Visite
from patients.models import Patient

from .models import (
    Deces, Hospitalisation,
    MouvementPatient, Sortie,
)
from admission.models import EpisodeATU, Admission

class HospitalisationFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Hospitalisation
        fields = [
            'admission', 'date_heure_entree',
            'service', 'chambre', 'lit', 'unite',
            'motif_hospitalisation', 'diagnostic_admission',
            'id_medecin_responsable', 'id_utilisateur_validateur',
        ]
        widgets = {
            'date_heure_entree': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif_hospitalisation': forms.Textarea(attrs={'rows': 3}),
            'diagnostic_admission': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['service'].queryset = Service.objects.order_by('nom')
        self.fields['chambre'].queryset = Chambre.objects.select_related('service').order_by('service__nom', 'numero')
        # Filtrer les admissions du patient
        self.fields['admission'].queryset = (
            Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
            if patient else Admission.objects.none()
        )

    def clean(self):
        cleaned = super().clean()
        admission = cleaned.get('admission')
        if admission and not self.instance.pk:
            qs = Hospitalisation.objects.filter(
                admission=admission, date_heure_sortie__isnull=True,
            )
            if qs.exists():
                raise ValidationError(
                    "Cette admission a déjà une hospitalisation active. "
                    "Clôturez-la avant d'en créer une nouvelle."
                )
        return cleaned


class SortieFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Sortie
        fields = [
            'hospitalisation', 'admission',
            'type_sortie', 'motif', 'note', 'diagnostic',
            'date_heure', 'id_medecin', 'engagement',
            'service_destinataire', 'document',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif': forms.Textarea(attrs={'rows': 2}),
            'note': forms.Textarea(attrs={'rows': 2}),
            'diagnostic': forms.Textarea(attrs={'rows': 2}),
            'engagement': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['hospitalisation'].queryset = (
            Hospitalisation.objects.filter(
                patient=patient, date_heure_sortie__isnull=True,
            ).order_by('-date_heure_entree')
            if patient else Hospitalisation.objects.none()
        )
        self.fields['hospitalisation'].required = False
        self.fields['admission'].queryset = (
            Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
            if patient else Admission.objects.none()
        )
        self.fields['admission'].required = False
        self.fields['service_destinataire'].queryset = Service.objects.order_by('nom')


class DecesFormPatient(BootstrapFormMixin, forms.ModelForm):
    manoeuvres_choisies = forms.MultipleChoiceField(
        choices=[], required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Manœuvres de réanimation effectuées',
    )

    class Meta:
        model = Deces
        fields = [
            'episode_atu', 'hospitalisation',
            'date_heure_deces',
            'cause_directe', 'cause_initiale', 'cause_associee', 'type_cause',
            'manoeuvres_choisies', 'manoeuvres_reanimation', 'duree_reanimation',
            'autopsie_demandee', 'autopsie_realisee', 'certificat_etabli',
            'id_medecin_constat', 'id_medecin_certificateur',
            'observations', 'enregistrement',
        ]
        widgets = {
            'date_heure_deces': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'cause_directe': forms.Textarea(attrs={'rows': 2}),
            'cause_initiale': forms.Textarea(attrs={'rows': 2}),
            'cause_associee': forms.Textarea(attrs={'rows': 2}),
            'manoeuvres_reanimation': forms.Textarea(attrs={'rows': 3}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        from .constants import MANOEUVRE_REANIMATION_CHOICES
        self.patient = patient
        self.fields['manoeuvres_choisies'].choices = MANOEUVRE_REANIMATION_CHOICES
        self.fields['episode_atu'].queryset = (
            EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
            if patient else EpisodeATU.objects.none()
        )
        self.fields['episode_atu'].required = False
        self.fields['hospitalisation'].queryset = (
            Hospitalisation.objects.filter(patient=patient).order_by('-date_heure_entree')
            if patient else Hospitalisation.objects.none()
        )
        self.fields['hospitalisation'].required = False
        if self.instance and self.instance.pk:
            self.fields['manoeuvres_choisies'].initial = self.instance.manoeuvres_choisies or []

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('episode_atu') and not cleaned.get('hospitalisation'):
            raise ValidationError(
                "Un décès doit être lié à un épisode ATU ou à une hospitalisation."
            )
        return cleaned


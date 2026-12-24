"""
Formulaires M10 — parcours (contexte patient).

Ces formulaires sont utilisés dans la fiche patient (`views_patient.py`).
Le patient est passé en paramètre `patient=` à l'instanciation, et ses
objets (visites, admissions, hospitalisations) sont filtrés en conséquence.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from etablissements.models import Chambre, Service, StatutLit, Unite
from consultations.models import Visite
from patients.models import Patient

from .models import (
    Admission, EpisodeATU
)


class EpisodeATUFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EpisodeATU
        fields = [
            'visite', 'patient_anonyme',
            'date_heure_arrivee', 'mode_arrivee', 'triage',
            'statut_episode', 'duree',
            'raison', 'action', 'decision',
            'enregistrement',
        ]
        widgets = {
            'date_heure_arrivee': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'raison': forms.Textarea(attrs={'rows': 3}),
            'action': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['visite'].queryset = (
            Visite.objects.filter(patient=patient).order_by('-date', '-heure_debut')
            if patient else Visite.objects.none()
        )
        self.fields['visite'].required = False
        if patient and not self.instance.pk:
            # Nouveau : par défaut, non anonyme
            self.fields['patient_anonyme'].initial = False

    def clean(self):
        cleaned = super().clean()
        anonyme = cleaned.get('patient_anonyme', False)
        visite = cleaned.get('visite')
        if not anonyme and not visite:
            raise ValidationError(
                "Renseignez une visite OU cochez « Patient(e) non enregistré(e) »."
            )
        return cleaned


class AdmissionFormPatient(BootstrapFormMixin, forms.ModelForm):
    numero_admission = forms.CharField(
        label='Numéro admission', required=False,
        help_text='Laisser vide pour génération automatique.',
        widget=forms.TextInput(attrs={'placeholder': 'ADM-2026-000001'}),
    )

    class Meta:
        model = Admission
        fields = [
            'numero_admission', 'episode_atu', # Il manque encore le champ 'visite'
            'date_heure_admission',
            'service', 'unite', 'motif_admission',
            'type_admission',
            'id_medecin_demandeur', 'id_utilisateur_enregistreur',
        ]
        widgets = {
            'date_heure_admission': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif_admission': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['service'].queryset = Service.objects.order_by('nom')
        self.fields['unite'].queryset = Unite.objects.select_related('service').order_by('service__nom', 'nom')
        self.fields['episode_atu'].required = False
        # Filtrer les épisodes ATU du patient
        self.fields['episode_atu'].queryset = (
            EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
            if patient else EpisodeATU.objects.none()
        )
        if self.instance and self.instance.pk:
            self.fields['numero_admission'].initial = self.instance.numero_admission

    def clean_numero_admission(self):
        val = (self.cleaned_data.get('numero_admission') or '').strip()
        if not val:
            return ''
        qs = Admission.all_objects.filter(numero_admission=val)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Ce numéro d'admission est déjà utilisé.")
        return val


"""
Formulaires M11 — actes (contexte patient).

Le patient est passé en paramètre `patient=` à l'instanciation.
Les visites / ATU / admissions / hospitalisations sont filtrés sur ce patient.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin, make_inline_formset
from etablissements.models import Service
from consultations.models import Visite
from admission.models import Admission, EpisodeATU
from hospitalisation.models import Hospitalisation

from .models import (
    ExamenItemAdmission, ExamenItemConsultation,
    ExamenItemResultatAdmission, ExamenItemResultatConsultation,
    PrelevementExamenAdmission, PrelevementExamenConsultation,
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN — CONSULTATION (patient)              ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenConsultationFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PrescriptionExamenConsultation
        fields = [
            'visite', 'episode_atu',
            'type_examen', 'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire', 'statut',
            'urgent', 'livre', 'document_associe',
        ]
        widgets = {
            'date_heure_prescription': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'indication': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        if patient:
            self.fields['visite'].queryset = Visite.objects.filter(patient=patient).order_by('-date')
            self.fields['episode_atu'].queryset = EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
        else:
            self.fields['visite'].queryset = Visite.objects.none()
            self.fields['episode_atu'].queryset = EpisodeATU.objects.none()
        self.fields['episode_atu'].required = False
        self.fields['service_destinataire'].queryset = Service.objects.order_by('nom')

    def clean(self):
        cleaned = super().clean()
        visite = cleaned.get('visite')
        episode_atu = cleaned.get('episode_atu')
        if episode_atu and visite and episode_atu.visite_id != visite.pk:
            raise ValidationError("L'épisode ATU ne correspond pas à la visite.")
        return cleaned


class PrescriptionExamenAdmissionFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PrescriptionExamenAdmission
        fields = [
            'admission', 'hospitalisation',
            'type_examen', 'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire', 'statut',
            'urgent', 'livre', 'document_associe',
        ]
        widgets = {
            'date_heure_prescription': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'indication': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        if patient:
            self.fields['admission'].queryset = Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.filter(patient=patient).order_by('-date_heure_entree')
        else:
            self.fields['admission'].queryset = Admission.objects.none()
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.none()
        self.fields['hospitalisation'].required = False
        self.fields['service_destinataire'].queryset = Service.objects.order_by('nom')

    def clean(self):
        cleaned = super().clean()
        admission = cleaned.get('admission')
        hospitalisation = cleaned.get('hospitalisation')
        if hospitalisation and admission and hospitalisation.admission_id != admission.pk:
            raise ValidationError("L'hospitalisation ne correspond pas à l'admission.")
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  RÉSULTATS (patient)                                       ║
# ╚════════════════════════════════════════════════════════════╝

class ExamenItemResultatConsultationFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ExamenItemResultatConsultation
        fields = [
            'valeur', 'valeurs_reference', 'interpretation',
            'conclusion', 'date_resultat', 'resultat_provisoire',
            'id_professionnel_validateur', 'date_validation',
            'document_associe',
        ]
        widgets = {
            'date_resultat': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_validation': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'valeur': forms.Textarea(attrs={'rows': 2}),
            'conclusion': forms.Textarea(attrs={'rows': 2}),
        }


class ExamenItemResultatAdmissionFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ExamenItemResultatAdmission
        fields = [
            'valeur', 'valeurs_reference', 'interpretation',
            'conclusion', 'date_resultat', 'resultat_provisoire',
            'id_professionnel_validateur', 'date_validation',
            'document_associe',
        ]
        widgets = {
            'date_resultat': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_validation': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'valeur': forms.Textarea(attrs={'rows': 2}),
            'conclusion': forms.Textarea(attrs={'rows': 2}),
        }


# ╔════════════════════════════════════════════════════════════╗
# ║  FORMSETS INLINE (patient)                                 ║
# ╚════════════════════════════════════════════════════════════╝

ExamenItemConsultationFormSetPatient = make_inline_formset(
    parent_model=PrescriptionExamenConsultation,
    child_model=ExamenItemConsultation,
    child_fields=['nom', 'description'],
    extra=1,
)

ExamenItemAdmissionFormSetPatient = make_inline_formset(
    parent_model=PrescriptionExamenAdmission,
    child_model=ExamenItemAdmission,
    child_fields=['nom', 'description'],
    extra=1,
)

PrelevementExamenConsultationFormSetPatient = make_inline_formset(
    parent_model=PrescriptionExamenConsultation,
    child_model=PrelevementExamenConsultation,
    child_fields=['type_prelevement', 'date_heure', 'id_professionnel', 'notes'],
    extra=0,
)

PrelevementExamenAdmissionFormSetPatient = make_inline_formset(
    parent_model=PrescriptionExamenAdmission,
    child_model=PrelevementExamenAdmission,
    child_fields=['type_prelevement', 'date_heure', 'id_professionnel', 'notes'],
    extra=0,
)



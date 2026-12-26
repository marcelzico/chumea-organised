"""
Formulaires M11 — actes (contexte global).

7 formulaires principaux :
- PrescriptionExamenConsultationForm
- PrescriptionExamenAdmissionForm
- PrescriptionTraitementForm
- TraitementItemTemplateForm
- ProtocoleForm
- TraitementItemInstanceForm (pour ajustement individuel)
- SuiviTraitementForm

7 formsets inline :
- ExamenItemConsultationFormSet (dans PrescriptionExamenConsultation)
- ExamenItemAdmissionFormSet (dans PrescriptionExamenAdmission)
- PrelevementExamenConsultationFormSet (dans PrescriptionExamenConsultation)
- PrelevementExamenAdmissionFormSet (dans PrescriptionExamenAdmission)
- TraitementItemInstanceFormSet (dans PrescriptionTraitement)
- ProtocoleItemFormSet (dans Protocole)

+ ExamenItemResultat est géré directement dans ExamenItemResultatForm (via inline
  dans ExamenItem, mais ExamenItem est déjà inline — double inline impossible).
  → ExamenItemResultat est édité via une vue dédiée (ExamenItemResultatUpdateView).
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin, make_inline_formset
from patients.models import Patient
from etablissements.models import Service
from consultations.models import Visite
from admission.models import Admission, EpisodeATU
from hospitalisation.models import Hospitalisation

from .models import (
    PrescriptionTraitement, Protocole, ProtocoleItem,
    SuiviTraitement, TraitementItemInstance, TraitementItemTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION TRAITEMENT                                   ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionTraitementForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PrescriptionTraitement
        fields = [
            'patient', 'visite', 'episode_atu', 'admission', 'hospitalisation',
            'version', 'type_ajustement', 'motif_ajustement',
            'date_heure', 'id_prescripteur',
            'indication', 'notes_cliniques', 'protocole_source',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif_ajustement': forms.Textarea(attrs={'rows': 2}),
            'indication': forms.Textarea(attrs={'rows': 2}),
            'notes_cliniques': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['visite'].queryset = Visite.objects.select_related('patient').order_by('-date_heure')
        self.fields['episode_atu'].queryset = EpisodeATU.objects.select_related('visite__patient').order_by('-date_heure_arrivee')
        self.fields['admission'].queryset = Admission.objects.select_related('patient').order_by('-date_heure_admission')
        self.fields['hospitalisation'].queryset = Hospitalisation.objects.select_related('patient').order_by('-date_heure_entree')
        for f in ('visite', 'episode_atu', 'admission', 'hospitalisation'):
            self.fields[f].required = False
        self.fields['protocole_source'].queryset = Protocole.objects.filter(est_actif=True).order_by('categorie', 'nom')

    def clean(self):
        cleaned = super().clean()
        contextes = [cleaned.get('visite'), cleaned.get('episode_atu'),
                     cleaned.get('admission'), cleaned.get('hospitalisation')]
        if sum(1 for c in contextes if c) == 0:
            raise ValidationError("Renseigner au moins un contexte (visite, ATU, admission ou hospitalisation).")
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT — TEMPLATE                                     ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TraitementItemTemplate
        fields = [
            'nom', 'type', 'forme_galenique', 'dosage',
            'administration_route', 'frequence_code', 'frequence',
            'duree', 'instructions', 'categorie', 'version',
            'est_actif', 'est_par_defaut',
        ]
        widgets = {
            'instructions': forms.Textarea(attrs={'rows': 3}),
        }


# ╔════════════════════════════════════════════════════════════╗
# ║  PROTOCOLE                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class ProtocoleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Protocole
        fields = ['nom', 'description', 'categorie', 'est_actif']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT — INSTANCE                                     ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemInstanceForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TraitementItemInstance
        fields = [
            'prescription', 'template_source',
            'type', 'nom', 'forme_galenique', 'dosage',
            'administration_route', 'frequence_code', 'frequence',
            'duree', 'quantite', 'date_debut', 'date_fin',
            'instructions', 'symptomatique', 'etiologique',
        ]
        widgets = {
            'date_debut': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'date_fin': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'instructions': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['template_source'].queryset = TraitementItemTemplate.objects.filter(est_actif=True).order_by('nom')


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI DE TRAITEMENT                                       ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviTraitementForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SuiviTraitement
        fields = [
            'item_instance', 'type_suivi', 'date_heure_prevue',
            'date_heure_effective', 'pris', 'id_professionnel',
            'notes', 'effet_indesirable',
        ]
        widgets = {
            'date_heure_prevue': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'date_heure_effective': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'notes': forms.Textarea(attrs={'rows': 2}),
            'effet_indesirable': forms.Textarea(attrs={'rows': 2}),
        }


TraitementItemInstanceFormSet = make_inline_formset(
    parent_model=PrescriptionTraitement,
    child_model=TraitementItemInstance,
    child_fields=[
        'type', 'nom', 'forme_galenique', 'dosage',
        'administration_route', 'frequence_code', 'frequence',
        'duree', 'quantite', 'symptomatique', 'etiologique',
    ],
    extra=1,
)

ProtocoleItemFormSet = make_inline_formset(
    parent_model=Protocole,
    child_model=ProtocoleItem,
    child_fields=['template', 'ordre', 'ajustable'],
    extra=1,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — source de vérité                        ║
# ╚════════════════════════════════════════════════════════════╝

FK_CONFIG = {
    'PrescriptionExamenAdmission': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'admission_id': ('admission', Admission, 'id'),
        'hospitalisation_id': ('hospitalisation', Hospitalisation, 'id'),
        'service_destinataire_code': ('service_destinataire', Service, 'code'),
    },
    'TraitementItemTemplate': {},
    'Protocole': {},
}


COLONNES_IMPORT_EXPORT = {
    'PrescriptionExamenConsultation': [
        ('patient__numero_patient', 'patient_numero'),
        ('visite__id', 'visite_id'),
        ('episode_atu__id', 'episode_atu_id'),
        ('type_examen', 'type_examen'),
        ('indication', 'indication'),
        ('date_heure_prescription', 'date_heure_prescription'),
        ('service_destinataire__code', 'service_destinataire_code'),
        ('statut', 'statut'),
        ('urgent', 'urgent'),
        ('livre', 'livre'),
    ],
    'PrescriptionExamenAdmission': [
        ('patient__numero_patient', 'patient_numero'),
        ('admission__id', 'admission_id'),
        ('hospitalisation__id', 'hospitalisation_id'),
        ('type_examen', 'type_examen'),
        ('indication', 'indication'),
        ('date_heure_prescription', 'date_heure_prescription'),
        ('service_destinataire__code', 'service_destinataire_code'),
        ('statut', 'statut'),
        ('urgent', 'urgent'),
        ('livre', 'livre'),
    ],
    'ExamenItemConsultation': [
        ('prescription__id', 'prescription_id'),
        ('nom', 'nom'),
        ('description', 'description'),
    ],
    'ExamenItemAdmission': [
        ('prescription__id', 'prescription_id'),
        ('nom', 'nom'),
        ('description', 'description'),
    ],
    'TraitementItemTemplate': [
        ('nom', 'nom'),
        ('type', 'type'),
        ('forme_galenique', 'forme_galenique'),
        ('dosage', 'dosage'),
        ('administration_route', 'administration_route'),
        ('frequence_code', 'frequence_code'),
        ('frequence', 'frequence'),
        ('duree', 'duree'),
        ('instructions', 'instructions'),
        ('categorie', 'categorie'),
        ('version', 'version'),
        ('est_actif', 'est_actif'),
        ('est_par_defaut', 'est_par_defaut'),
    ],
    'Protocole': [
        ('nom', 'nom'),
        ('description', 'description'),
        ('categorie', 'categorie'),
        ('est_actif', 'est_actif'),
    ],
}


ORDRE_EXPORT = {
    'PrescriptionExamenConsultation': ('patient__numero_patient', '-date_heure_prescription'),
    'PrescriptionExamenAdmission': ('patient__numero_patient', '-date_heure_prescription'),
    'ExamenItemConsultation': ('prescription__id', 'nom'),
    'ExamenItemAdmission': ('prescription__id', 'nom'),
    'TraitementItemTemplate': ('categorie', 'nom', '-version'),
    'Protocole': ('categorie', 'nom'),
}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'visite_id': '<uuid>',
    'episode_atu_id': '<uuid>',
    'admission_id': '<uuid>',
    'hospitalisation_id': '<uuid>',
    'prescription_id': '<uuid>',
    'service_destinataire_code': 'LABO',
    'type_examen': 'biologie',
    'indication': 'Suspicion d\'anémie',
    'date_heure_prescription': '2026-03-15 10:45',
    'statut': 'prescrit',
    'urgent': 'false',
    'livre': 'true',
    'nom': 'NFS',
    'description': 'À jeun 12h',
    'type': 'medicament',
    'forme_galenique': 'comprime',
    'dosage': '500 mg',
    'administration_route': 'orale',
    'frequence_code': '3x/j',
    'frequence': '3 fois par jour',
    'duree': '5 jours',
    'instructions': 'Après les repas',
    'categorie': 'general',
    'version': '1',
    'est_actif': 'true',
    'est_par_defaut': 'false',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — formulaires                             ║
# ╚════════════════════════════════════════════════════════════╝

class ImportFileForm(BootstrapFormMixin, forms.Form):
    fichier = forms.FileField(
        label='Fichier à importer',
        help_text='Formats acceptés : JSON, CSV, XLSX.',
    )
    mode = forms.ChoiceField(
        label='Mode',
        choices=[
            ('valider', 'Valider uniquement (prévisualisation)'),
            ('executer', 'Valider et importer'),
        ],
        initial='valider',
        widget=forms.RadioSelect,
    )


class ExportForm(BootstrapFormMixin, forms.Form):
    format = forms.ChoiceField(
        label='Format',
        choices=[('csv', 'CSV'), ('xlsx', 'Excel (XLSX)')],
        initial='csv',
    )


class TraitementItemTemplateImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TraitementItemTemplate
        fields = [
            'nom', 'type', 'forme_galenique', 'dosage',
            'administration_route', 'frequence_code', 'frequence',
            'duree', 'instructions', 'categorie', 'version',
            'est_actif', 'est_par_defaut',
        ]


class ProtocoleImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Protocole
        fields = ['nom', 'description', 'categorie', 'est_actif']



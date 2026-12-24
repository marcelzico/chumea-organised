"""
Formulaires M10 — parcours (version remaniée).
Pattern socle : BootstrapFormMixin, make_inline_formset,
FK_CONFIG / COLONNES_IMPORT_EXPORT / ORDRE_EXPORT / exemple_ligne_pour.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin, make_inline_formset
from etablissements.models import Chambre, Service, StatutLit, Unite
from patients.models import Patient
from consultations.models import Visite

from .models import (
    Admission, EpisodeATU
)




# ╔════════════════════════════════════════════════════════════╗
# ║  EPISODE ATU                                               ║
# ╚════════════════════════════════════════════════════════════╝

class EpisodeATUForm(BootstrapFormMixin, forms.ModelForm):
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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['visite'].queryset = (
            Visite.objects.select_related('patient').order_by('-date', '-heure_debut')
        )
        self.fields['visite'].required = False

    def clean(self):
        cleaned = super().clean()
        anonyme = cleaned.get('patient_anonyme', False)
        visite = cleaned.get('visite')
        if not anonyme and not visite:
            raise ValidationError(
                "Renseignez une visite OU cochez « Patient(e) non enregistré(e) »."
            )
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class AdmissionForm(BootstrapFormMixin, forms.ModelForm):
    numero_admission = forms.CharField(
        label='Numéro admission', required=False,
        help_text='Laisser vide pour génération automatique.',
        widget=forms.TextInput(attrs={'placeholder': 'ADM-2026-000001'}),
    )

    class Meta:
        model = Admission
        fields = [
            'numero_admission', 'patient', 'episode_atu', # Il manque encore le champ 'visite'
            'date_heure_admission',
            'service', 'unite', 'motif_admission',
            'type_admission',
            'id_medecin_demandeur', 'id_utilisateur_enregistreur',
        ]
        widgets = {
            'date_heure_admission': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif_admission': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['service'].queryset = Service.objects.order_by('nom')
        self.fields['unite'].queryset = Unite.objects.select_related('service').order_by('service__nom', 'nom')
        self.fields['episode_atu'].required = False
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


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — source de vérité                        ║
# ╚════════════════════════════════════════════════════════════╝

FK_CONFIG = {

    'EpisodeATU': {
        'visite_id': ('visite', Visite, 'id'),
    },
    'Admission': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'episode_atu_id': ('episode_atu', EpisodeATU, 'id'),
        'service_code': ('service', Service, 'code'),
        'unite_nom': ('unite', Unite, 'nom'),
    },
    
}


COLONNES_IMPORT_EXPORT = {

    'EpisodeATU': [
        ('visite__id', 'visite_id'),
        ('patient_anonyme', 'patient_anonyme'),
        ('date_heure_arrivee', 'date_heure_arrivee'),
        ('mode_arrivee', 'mode_arrivee'),
        ('triage', 'triage'),
        ('statut_episode', 'statut_episode'),
        ('duree', 'duree'),
        ('raison', 'raison'),
        ('action', 'action'),
        ('decision', 'decision'),
    ],
    'Admission': [
        ('numero_admission', 'numero_admission'),
        ('patient__numero_patient', 'patient_numero'),
        ('episode_atu__id', 'episode_atu_id'),
        ('date_heure_admission', 'date_heure_admission'),
        ('service__code', 'service_code'),
        ('unite__nom', 'unite_nom'),
        ('motif_admission', 'motif_admission'),
        ('type_admission', 'type_admission'),
        ('statut', 'statut'),
    ],
    }


ORDRE_EXPORT = {
    'EpisodeATU': ('-date_heure_arrivee',),
    'Admission': ('patient__numero_patient', '-date_heure_admission'),
}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'visite_id': '<uuid>',
    'episode_atu_id': '<uuid>',
    'admission_id': '<uuid>',
    'hospitalisation_id': '<uuid>',
    'service_code': 'PED',
    'unite_nom': 'Pédiatrie A',
    'statut_lit_code': 'LIBRE',
    'lit_numero': '101A',
    'service_destinataire_code': 'PED',
    'ancienne_unite_nom': '',
    'nouvelle_unite_nom': 'Pédiatrie B',
    'patient_anonyme': 'false',
    'date_heure_arrivee': '2026-03-15 08:30',
    'date_heure_admission': '2026-03-15 10:00',
    'date_heure_entree': '2026-03-15 11:00',
    'date_heure_sortie': '',
    'date_heure': '2026-03-15 10:00',
    'date_heure_deces': '2026-03-15 22:00',
    'mode_arrivee': 'spontane',
    'triage': 'orange',
    'statut_episode': 'en_cours',
    'duree': '2h',
    'raison': 'Fièvre + déshydratation',
    'action': 'Perfusion SSI 500 mL + paracétamol 15 mg/kg',
    'decision': 'hospitalisation',
    'motif_admission': 'Déshydratation sévère',
    'type_admission': 'atu',
    'statut': 'brouillon',
    'motif_hospitalisation': 'Paludisme grave',
    'diagnostic_admission': 'Paludisme',
    'type_mouvement': 'transfert_lit',
    'motif': '',
    'type_sortie': 'amelioration',
    'note': '',
    'diagnostic': 'Paludisme guéri',
    'engagement': '',
    'cause_directe': 'Arrêt cardio-respiratoire',
    'cause_initiale': 'Paludisme grave',
    'cause_associee': 'Anémie sévère',
    'type_cause': 'naturelle',
    'manoeuvres_reanimation': 'RCP 30 min, intubation, adrénaline x3',
    'duree_reanimation': '30 min',
    'autopsie_demandee': 'false',
    'autopsie_realisee': 'false',
    'certificat_etabli': 'false',
    'observations': '',
    'nom': 'Pédiatrie A',
    'code': 'PEDA',
    'description': '',
    'numero_lit': '101A',
    'numero_admission': '',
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


class EpisodeATUImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EpisodeATU
        fields = [
            'visite', 'patient_anonyme', 'date_heure_arrivee',
            'mode_arrivee', 'triage', 'statut_episode', 'duree',
            'raison', 'action', 'decision',
        ]


class AdmissionImportForm(BootstrapFormMixin, forms.ModelForm):
    numero_admission = forms.CharField(required=False)

    class Meta:
        model = Admission
        fields = [
            'numero_admission', 'patient', 'episode_atu',
            'date_heure_admission', 'service', 'unite',
            'motif_admission', 'type_admission', 'statut',
        ]

    def clean_numero_admission(self):
        val = (self.cleaned_data.get('numero_admission') or '').strip()
        if not val:
            return ''
        if Admission.all_objects.filter(numero_admission=val).exists():
            raise ValidationError("Ce numéro d'admission est déjà utilisé.")
        return val


        
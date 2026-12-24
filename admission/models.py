"""
Modèles M10 parcours — version remaniée.

Workflow : Patient → Visite → EpisodeATU → Admission → Hospitalisation → Sortie
Modèle transversal : Deces (documentation post-urgence ou hospitalière).
Lit est gardé dans parcours pour l'instant (déplacement futur).
Unite : référentiel d'unités fonctionnelles (dans parcours).
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import BaseModel
from etablissements.models import Service

from consultations.models import Visite
from . import constants
from etablissements.models import Unite


# ╔════════════════════════════════════════════════════════════╗
# ║  ÉPISODE ATU                                               ║
# ╚════════════════════════════════════════════════════════════╝

class EpisodeATU(BaseModel):
    visite = models.ForeignKey(
        Visite, on_delete=models.CASCADE,
        null=True, blank=True, related_name='episodes_atu',
        verbose_name='Visite',
    )
    patient_anonyme = models.BooleanField(
        default=False, verbose_name="Patient(e) non enregistré(e)",
    )
    date_heure_arrivee = models.DateTimeField(
        default=timezone.now, verbose_name="Date et heure d'arrivée",
    )
    mode_arrivee = models.CharField(
        max_length=32, choices=constants.MODE_ARRIVEE_CHOICES,
        blank=True, verbose_name="Mode d'arrivée",
    )
    triage = models.CharField(
        max_length=50, null=True, blank=True,
        choices=constants.TRIAGE_CHOICES, verbose_name='Triage',
    )
    statut_episode = models.CharField(
        max_length=32, choices=constants.STATUT_EPISODE_CHOICES,
        default='en_cours', verbose_name='Statut épisode',
    )
    date_heure_cloture = models.DateTimeField(
        null=True, blank=True, verbose_name='Date et heure de clôture',
    )
    duree = models.CharField(
        max_length=50, blank=True,
        verbose_name="Durée de séjour aux urgences",
        help_text="Saisie libre (ex. « 2h », « 30 min »).",
    )
    raison = models.TextField(
        blank=True, null=True,
        help_text="Raison ou diagnostic / signe d'appel d'urgence",
    )
    action = models.TextField(
        blank=True, null=True,
        help_text="Gestes de prise en charge effectués "
                  "(médicaments, doses, manœuvres, …)",
    )
    decision = models.CharField(
        max_length=50, choices=constants.DECISION_CHOICES,
        blank=True, null=True, verbose_name='Décision',
    )
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Créé par',
    )
    enregistrement = models.FileField(
        upload_to='parcours/atu/audio/%Y/%m/',
        blank=True, null=True,
        verbose_name="Enregistrement audio",
        help_text="Enregistrement audio de l'urgence (optionnel).",
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Épisode ATU'
        verbose_name_plural = 'Épisodes ATU'
        ordering = ['-date_heure_arrivee']
        indexes = [
            models.Index(fields=['visite', '-date_heure_arrivee']),
            models.Index(fields=['statut_episode']),
        ]

    def __str__(self):
        patient = self.visite.patient if self.visite else None
        if patient:
            return f"ATU {patient.numero_patient} — {self.date_heure_arrivee:%Y-%m-%d %H:%M}"
        return f"ATU (anonyme) — {self.date_heure_arrivee:%Y-%m-%d %H:%M}"

    @property
    def patient(self):
        """Patient effectif (via la visite). None si patient anonyme sans visite."""
        return self.visite.patient if self.visite else None

    @property
    def duree_calcul_automatique(self):
        """Durée calculée entre arrivée et clôture (None si non clôturé)."""
        if self.date_heure_cloture and self.date_heure_arrivee:
            return self.date_heure_cloture - self.date_heure_arrivee
        return None

    def clean(self):
        super().clean()
        if not self.patient_anonyme and not self.visite_id:
            raise ValidationError(
                "Une visite est obligatoire pour un patient identifié. "
                "Cochez « Patient(e) non enregistré(e) » si le patient est anonyme."
            )

    def clore(self):
        if self.statut_episode == 'cloture':
            return
        self.statut_episode = 'cloture'
        self.date_heure_cloture = timezone.now()
        self.save(update_fields=['statut_episode', 'date_heure_cloture', 'updated_at'])


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION (allégée)                                       ║
# ╚════════════════════════════════════════════════════════════╝

class Admission(BaseModel):
    numero_admission = models.CharField(
        max_length=32, unique=True, db_index=True,
        verbose_name='Numéro admission',
    )
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='admissions', verbose_name='Patient',
    )
    visite = models.ForeignKey(
        Visite, on_delete=models.SET_NULL, 
        null=True, blank=True, related_name='admissions'
    )
    
    episode_atu = models.ForeignKey(
        EpisodeATU, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='admissions',
        verbose_name='Épisode ATU',
        help_text="Optionnel — laisser vide pour une admission directe (sans passage ATU).",
    )
    date_heure_admission = models.DateTimeField(
        default=timezone.now, verbose_name="Date et heure d'admission",
    )
    date_heure_validation = models.DateTimeField(
        null=True, blank=True, verbose_name='Date et heure de validation',
    )
    id_utilisateur_enregistreur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Utilisateur enregistreur',
    )
    id_utilisateur_validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Utilisateur validateur',
    )
    service = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='admissions',
        verbose_name='Service',
    )
    unite = models.ForeignKey(
        Unite, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='admissions',
        verbose_name='Unité',
    )
    motif_admission = models.TextField(blank=True, verbose_name="Motif d'admission")
    type_admission = models.CharField(
        max_length=32, choices=constants.TYPE_ADMISSION_CHOICES,
        default='atu', verbose_name="Type d'admission",
    )
    id_medecin_demandeur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Médecin demandeur',
    )
    statut = models.CharField(
        max_length=32, choices=constants.STATUT_ADMISSION_CHOICES,
        default='brouillon', verbose_name='Statut',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Admission'
        verbose_name_plural = 'Admissions'
        ordering = ['-date_heure_admission']
        indexes = [
            models.Index(fields=['patient', '-date_heure_admission']),
            models.Index(fields=['statut']),
            models.Index(fields=['numero_admission']),
        ]

    def __str__(self):
        return f"{self.numero_admission} — {self.patient.numero_patient}"

    @property
    def visite(self):
        """Visite liée (via EpisodeATU). None si admission directe sans ATU."""
        return self.episode_atu.visite if self.episode_atu_id else None

    def save(self, *args, **kwargs):
        if not self.numero_admission:
            year = timezone.now().year
            last = (
                Admission.all_objects
                .filter(numero_admission__startswith=f'ADM-{year}-')
                .order_by('-numero_admission')
                .values_list('numero_admission', flat=True)
                .first()
            )
            if last:
                try:
                    seq = int(last.split('-')[-1]) + 1
                except ValueError:
                    seq = 1
            else:
                seq = 1
            self.numero_admission = f'ADM-{year}-{seq:06d}'
        super().save(*args, **kwargs)

    def valider(self, utilisateur=None):
        if self.statut == 'valide':
            return
        self.statut = 'valide'
        self.date_heure_validation = timezone.now()
        if utilisateur is not None:
            self.id_utilisateur_validateur = utilisateur
        self.save(update_fields=['statut', 'date_heure_validation',
                                 'id_utilisateur_validateur', 'updated_at'])


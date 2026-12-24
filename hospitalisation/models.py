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
from etablissements.models import Service, Chambre, StatutLit, Unite, Lit
from admission.models import EpisodeATU, Admission

from consultations.models import Visite
from . import constants



# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION                                           ║
# ╚════════════════════════════════════════════════════════════╝

class Hospitalisation(BaseModel):
    admission = models.ForeignKey(
        Admission, on_delete=models.CASCADE,
        related_name='hospitalisations', verbose_name='Admission',
    )
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='hospitalisations', verbose_name='Patient',
    )
    date_heure_entree = models.DateTimeField(
        default=timezone.now, verbose_name="Date et heure d'entrée",
    )
    service = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hospitalisations',
        verbose_name='Service',
    )
    chambre = models.ForeignKey(
        Chambre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hospitalisations',
        verbose_name='Chambre',
    )
    lit = models.ForeignKey(
        Lit, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hospitalisations',
        verbose_name='Lit',
    )
    unite = models.ForeignKey(
        Unite, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hospitalisations',
        verbose_name='Unité',
    )
    motif_hospitalisation = models.TextField(blank=True, verbose_name='Motif')
    diagnostic_admission = models.TextField(blank=True, verbose_name="Diagnostic d'admission")
    id_medecin_responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Médecin responsable',
    )
    id_utilisateur_validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Utilisateur validateur',
    )
    date_heure_sortie = models.DateTimeField(
        null=True, blank=True, verbose_name='Date et heure de sortie',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Hospitalisation'
        verbose_name_plural = 'Hospitalisations'
        ordering = ['-date_heure_entree']
        indexes = [
            models.Index(fields=['patient', '-date_heure_entree']),
            models.Index(fields=['service']),
            models.Index(fields=['lit']),
        ]

    def __str__(self):
        return f"Hosp. {self.patient.numero_patient} — {self.date_heure_entree:%Y-%m-%d}"

    def est_active(self):
        return self.date_heure_sortie is None

    @property
    def duree_sejour(self):
        fin = self.date_heure_sortie or timezone.now()
        return fin - self.date_heure_entree

    def clean(self):
        super().clean()
        # Au plus une hospitalisation active par admission
        if self.admission_id and self.date_heure_sortie is None:
            qs = Hospitalisation.objects.filter(
                admission_id=self.admission_id,
                date_heure_sortie__isnull=True,
            ).exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError(
                    "Cette admission a déjà une hospitalisation active. "
                    "Clôturez-la avant d'en créer une nouvelle."
                )

    def sortir(self, utilisateur=None):
        """Clôture l'hospitalisation et libère le lit (si présent)."""
        if self.date_heure_sortie is not None:
            return
        self.date_heure_sortie = timezone.now()
        self.save(update_fields=['date_heure_sortie', 'updated_at'])
        if self.lit_id:
            self.lit.statut = self._statut_lit_libre()
            self.lit.save(update_fields=['statut', 'updated_at'])

    @staticmethod
    def _statut_lit_libre():
        return (
            StatutLit.objects.filter(statut='libre').first()
            or StatutLit.objects.filter(code='LIBRE').first()
        )


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT                                         ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatient(BaseModel):
    hospitalisation = models.ForeignKey(
        Hospitalisation, on_delete=models.CASCADE,
        related_name='mouvements', verbose_name='Hospitalisation',
    )
    type_mouvement = models.CharField(
        max_length=32, choices=constants.TYPE_MOUVEMENT_CHOICES,
        verbose_name='Type de mouvement',
    )
    ancien_service = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Ancien service',
    )
    ancienne_unite = models.ForeignKey(
        Unite, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Ancienne unité',
    )
    ancienne_chambre = models.ForeignKey(
        Chambre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Ancienne chambre',
    )
    ancien_lit = models.ForeignKey(
        Lit, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Ancien lit',
    )
    nouveau_service = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Nouveau service',
    )
    nouvelle_unite = models.ForeignKey(
        Unite, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Nouvelle unité',
    )
    nouvelle_chambre = models.ForeignKey(
        Chambre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Nouvelle chambre',
    )
    nouveau_lit = models.ForeignKey(
        Lit, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Nouveau lit',
    )
    motif = models.TextField(blank=True, verbose_name='Motif')
    date_heure = models.DateTimeField(default=timezone.now, verbose_name='Date et heure')
    id_utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Utilisateur',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Mouvement patient'
        verbose_name_plural = 'Mouvements patient'
        ordering = ['-date_heure']

    def __str__(self):
        return f"{self.get_type_mouvement_display()} — {self.hospitalisation_id}"

    def save(self, *args, **kwargs):
        """Libère l'ancien lit et occupe le nouveau (si renseignés)."""
        super().save(*args, **kwargs)
        if self.ancien_lit_id:
            statut_libre = Hospitalisation._statut_lit_libre()
            if statut_libre:
                self.ancien_lit.statut = statut_libre
                self.ancien_lit.save(update_fields=['statut', 'updated_at'])
        if self.nouveau_lit_id:
            hosp = self.hospitalisation
            hosp.lit = self.nouveau_lit
            hosp.save(update_fields=['lit', 'updated_at'])
            statut_occupe = (
                StatutLit.objects.filter(statut='occupe').first()
                or StatutLit.objects.filter(code='OCCUPE').first()
            )
            if statut_occupe:
                self.nouveau_lit.statut = statut_occupe
                self.nouveau_lit.save(update_fields=['statut', 'updated_at'])


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class Sortie(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='sorties', verbose_name='Patient',
    )
    hospitalisation = models.ForeignKey(
        Hospitalisation, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='sorties', verbose_name='Hospitalisation',
    )
    admission = models.ForeignKey(
        Admission, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='sorties', verbose_name='Admission',
    )
    type_sortie = models.CharField(
        max_length=32, choices=constants.TYPE_SORTIE_CHOICES,
        verbose_name='Type de sortie',
    )
    motif = models.TextField(blank=True, verbose_name='Motif')
    note = models.TextField(blank=True, verbose_name='Note')
    diagnostic = models.TextField(blank=True, verbose_name='Diagnostic')
    date_heure = models.DateTimeField(default=timezone.now, verbose_name='Date et heure')
    id_medecin = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Médecin',
    )
    engagement = models.TextField(blank=True, verbose_name='Engagement')
    service_destinataire = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Service destinataire',
    )
    document = models.FileField(
        upload_to='parcours/sorties/%Y/%m/',
        blank=True, null=True,
        verbose_name='Document',
        help_text="Ex : lettre de décharge si le patient demande la sortie.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Sortie'
        verbose_name_plural = 'Sorties'
        ordering = ['-date_heure']

    def __str__(self):
        return f"Sortie {self.patient.numero_patient} — {self.get_type_sortie_display()}"

    def save(self, *args, **kwargs):
        """Clôture automatiquement l'hospitalisation liée si elle est encore active."""
        super().save(*args, **kwargs)
        if self.hospitalisation_id and self.hospitalisation.date_heure_sortie is None:
            self.hospitalisation.date_heure_sortie = self.date_heure
            self.hospitalisation.save(update_fields=['date_heure_sortie', 'updated_at'])
            if self.hospitalisation.lit_id:
                statut_libre = Hospitalisation._statut_lit_libre()
                if statut_libre:
                    self.hospitalisation.lit.statut = statut_libre
                    self.hospitalisation.lit.save(update_fields=['statut', 'updated_at'])


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS                                                     ║
# ╚════════════════════════════════════════════════════════════╝

class Deces(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='deces', verbose_name='Patient',
    )
    episode_atu = models.ForeignKey(
        EpisodeATU, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='deces', verbose_name='Épisode ATU',
    )
    hospitalisation = models.ForeignKey(
        Hospitalisation, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='deces', verbose_name='Hospitalisation',
    )
    date_heure_deces = models.DateTimeField(
        default=timezone.now, verbose_name='Date et heure du décès',
    )
    cause_directe = models.TextField(verbose_name='Cause directe du décès')
    cause_initiale = models.TextField(blank=True, verbose_name='Cause initiale (si connue)')
    cause_associee = models.TextField(blank=True, verbose_name='Causes associées')
    type_cause = models.CharField(
        max_length=32, choices=constants.CAUSE_DECES_CHOICES,
        blank=True, verbose_name='Type de cause',
    )
    manoeuvres_reanimation = models.TextField(
        blank=True,
        help_text="Description des manœuvres de réanimation effectuées "
                  "(RCP, intubation, …)",
    )
    manoeuvres_choisies = models.JSONField(
        default=list, blank=True,
        help_text="Liste des codes de manœuvres (MANOEUVRE_REANIMATION_CHOICES).",
    )
    duree_reanimation = models.CharField(
        max_length=50, blank=True, verbose_name='Durée de la réanimation',
    )
    autopsie_demandee = models.BooleanField(default=False, verbose_name='Autopsie demandée')
    autopsie_realisee = models.BooleanField(default=False, verbose_name='Autopsie réalisée')
    certificat_etabli = models.BooleanField(default=False, verbose_name='Certificat de décès établi')
    id_medecin_constat = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Médecin constatant',
    )
    id_medecin_certificateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Médecin certificateur',
    )
    observations = models.TextField(blank=True, verbose_name='Observations')
    enregistrement = models.FileField(
        upload_to='parcours/deces/audio/%Y/%m/',
        blank=True, null=True,
        verbose_name='Enregistrement audio (optionnel)',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Décès'
        verbose_name_plural = 'Décès'
        ordering = ['-date_heure_deces']

    def __str__(self):
        return f"Décès {self.patient.numero_patient} — {self.date_heure_deces:%Y-%m-%d %H:%M}"

    def clean(self):
        super().clean()
        if not self.episode_atu_id and not self.hospitalisation_id:
            raise ValidationError(
                "Un décès doit être lié à un épisode ATU ou à une hospitalisation."
            )


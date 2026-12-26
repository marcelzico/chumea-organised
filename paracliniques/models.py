"""
Modèles M11 — app actes (version remaniée).

Deux blocs :
- Examens : 8 modèles (2 prescriptions + 2 items + 2 résultats + 2 prélèvements)
  → duplication Consultation / Admission pour gérer proprement les FK.
- Traitement : 6 modèles (PrescriptionTraitement, TraitementItemTemplate,
  TraitementItemInstance, Protocole, ProtocoleItem, SuiviTraitement).
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import BaseModel

from . import constants


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC EXAMENS — PRESCRIPTIONS                              ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractPrescriptionExamen(BaseModel):
    """Champs communs aux deux prescriptions d'examen."""

    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='%(class)s_set', verbose_name='Patient',
    )
    type_examen = models.CharField(
        max_length=32, choices=constants.TYPE_EXAMEN_CHOICES,
        verbose_name="Type d'examen",
    )
    indication = models.CharField(
        max_length=255, verbose_name='Indication',
        help_text="Pourquoi l'examen est prescrit (ex. suspicion d'anémie).",
    )
    date_heure_prescription = models.DateTimeField(
        default=timezone.now, verbose_name='Date et heure de prescription',
    )
    id_prescripteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Prescripteur',
    )
    service_destinataire = models.ForeignKey(
        'etablissements.Service', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Service destinataire',
    )
    statut = models.CharField(
        max_length=32, choices=constants.STATUT_EXAMEN_CHOICES,
        default='prescrit', verbose_name='Statut',
    )
    urgent = models.BooleanField(default=False, verbose_name='Urgent')
    livre = models.BooleanField(
        default=False, verbose_name='Livré',
        help_text="La prescription a-t-elle été remise au patient ?",
    )
    document_associe = models.FileField(
        upload_to='actes/examens/%Y/%m/', blank=True, null=True,
        verbose_name='Document associé',
    )

    class Meta:
        abstract = True
        ordering = ['-date_heure_prescription']
        indexes = [
            models.Index(fields=['patient', '-date_heure_prescription']),
            models.Index(fields=['statut']),
            models.Index(fields=['type_examen']),
        ]

    def __str__(self):
        return f"{self.get_type_examen_display()} — {self.patient.numero_patient}"


class PrescriptionExamenConsultation(AbstractPrescriptionExamen):
    """Prescription d'examen liée à une consultation ou un ATU."""
    visite = models.ForeignKey(
        'consultations.Visite', on_delete=models.CASCADE,
        related_name='prescriptions_examens', verbose_name='Visite',
    )
    episode_atu = models.ForeignKey(
        'admission.EpisodeATU', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_examens_consultation',
        verbose_name='Épisode ATU (optionnel)',
    )

    class Meta(AbstractPrescriptionExamen.Meta):
        verbose_name = "Prescription d'examen (consultation)"
        verbose_name_plural = "Prescriptions d'examen (consultation)"


class PrescriptionExamenAdmission(AbstractPrescriptionExamen):
    """Prescription d'examen liée à une admission ou une hospitalisation."""
    admission = models.ForeignKey(
        'admission.Admission', on_delete=models.CASCADE,
        related_name='prescriptions_examens', verbose_name='Admission',
    )
    hospitalisation = models.ForeignKey(
        'hospitalisation.Hospitalisation', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_examens',
        verbose_name='Hospitalisation (optionnelle)',
    )

    class Meta(AbstractPrescriptionExamen.Meta):
        verbose_name = "Prescription d'examen (admission)"
        verbose_name_plural = "Prescriptions d'examen (admission)"


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC EXAMENS — ITEMS                                      ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractExamenItem(BaseModel):
    """Champs communs aux deux types d'items d'examen."""

    nom = models.CharField(max_length=255, verbose_name='Nom')
    description = models.TextField(
        blank=True, verbose_name='Description',
        help_text="Conditions de prélèvement (à jeun, etc.) ou tout détail utile.",
    )

    class Meta:
        abstract = True
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Auto-création d'un ExamenItemResultat vide (si type_examen ∈ biologie/microbiologie)
        # Ou pour tous types (imagerie → compte-rendu dans le résultat)
        self._creer_resultat_si_absent()

    def _creer_resultat_si_absent(self):
        raise NotImplementedError


class ExamenItemConsultation(AbstractExamenItem):
    prescription = models.ForeignKey(
        PrescriptionExamenConsultation, on_delete=models.CASCADE,
        related_name='items', verbose_name='Prescription',
    )

    class Meta(AbstractExamenItem.Meta):
        verbose_name = "Item d'examen (consultation)"
        verbose_name_plural = "Items d'examen (consultation)"
        constraints = [
            models.UniqueConstraint(
                fields=['prescription', 'nom'],
                name='unique_item_examen_consultation',
            ),
        ]

    def _creer_resultat_si_absent(self):
        ExamenItemResultatConsultation.objects.get_or_create(examen_item=self)


class ExamenItemAdmission(AbstractExamenItem):
    prescription = models.ForeignKey(
        PrescriptionExamenAdmission, on_delete=models.CASCADE,
        related_name='items', verbose_name='Prescription',
    )

    class Meta(AbstractExamenItem.Meta):
        verbose_name = "Item d'examen (admission)"
        verbose_name_plural = "Items d'examen (admission)"
        constraints = [
            models.UniqueConstraint(
                fields=['prescription', 'nom'],
                name='unique_item_examen_admission',
            ),
        ]

    def _creer_resultat_si_absent(self):
        ExamenItemResultatAdmission.objects.get_or_create(examen_item=self)


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC EXAMENS — RÉSULTATS                                  ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractExamenItemResultat(BaseModel):
    """Champs communs aux deux types de résultats."""

    valeur = models.CharField(
        max_length=255, blank=True, verbose_name='Valeur',
        help_text="Résultat texte ou numérique. Pour imagerie : compte-rendu.",
    )
    valeurs_reference = models.CharField(
        max_length=255, blank=True, verbose_name='Valeurs de référence',
    )
    interpretation = models.CharField(
        max_length=32, choices=constants.INTERPRETATION_CHOICES,
        blank=True, verbose_name='Interprétation',
    )
    conclusion = models.TextField(blank=True, verbose_name='Conclusion')
    date_resultat = models.DateTimeField(
        null=True, blank=True, verbose_name='Date du résultat',
    )
    resultat_provisoire = models.BooleanField(
        default=False, verbose_name='Résultat provisoire',
    )
    id_professionnel_validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Professionnel validateur',
    )
    date_validation = models.DateTimeField(
        null=True, blank=True, verbose_name='Date de validation',
    )
    document_associe = models.FileField(
        upload_to='actes/resultats/%Y/%m/', blank=True, null=True,
        verbose_name='Document associé (compte-rendu scanné)',
    )

    class Meta:
        abstract = True

    def __str__(self):
        return f"Résultat {self.examen_item_id}"


class ExamenItemResultatConsultation(AbstractExamenItemResultat):
    examen_item = models.OneToOneField(
        ExamenItemConsultation, on_delete=models.CASCADE,
        related_name='resultat', verbose_name="Item d'examen",
    )

    class Meta(AbstractExamenItemResultat.Meta):
        verbose_name = 'Résultat (consultation)'
        verbose_name_plural = 'Résultats (consultation)'


class ExamenItemResultatAdmission(AbstractExamenItemResultat):
    examen_item = models.OneToOneField(
        ExamenItemAdmission, on_delete=models.CASCADE,
        related_name='resultat', verbose_name="Item d'examen",
    )

    class Meta(AbstractExamenItemResultat.Meta):
        verbose_name = 'Résultat (admission)'
        verbose_name_plural = 'Résultats (admission)'


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC EXAMENS — PRÉLÈVEMENTS                               ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractPrelevementExamen(BaseModel):
    """Champs communs aux deux types de prélèvements."""

    type_prelevement = models.CharField(
        max_length=32, choices=constants.TYPE_PRELEVEMENT_CHOICES,
        verbose_name='Type de prélèvement',
    )
    date_heure = models.DateTimeField(
        default=timezone.now, verbose_name='Date et heure',
    )
    id_professionnel = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Professionnel',
    )
    notes = models.TextField(blank=True, verbose_name='Notes')

    class Meta:
        abstract = True
        ordering = ['-date_heure']

    def __str__(self):
        return f"{self.get_type_prelevement_display()} — {self.date_heure:%Y-%m-%d %H:%M}"


class PrelevementExamenConsultation(AbstractPrelevementExamen):
    prescription = models.ForeignKey(
        PrescriptionExamenConsultation, on_delete=models.CASCADE,
        related_name='prelevements', verbose_name='Prescription',
    )

    class Meta(AbstractPrelevementExamen.Meta):
        verbose_name = 'Prélèvement (consultation)'
        verbose_name_plural = 'Prélèvements (consultation)'


class PrelevementExamenAdmission(AbstractPrelevementExamen):
    prescription = models.ForeignKey(
        PrescriptionExamenAdmission, on_delete=models.CASCADE,
        related_name='prelevements', verbose_name='Prescription',
    )

    class Meta(AbstractPrelevementExamen.Meta):
        verbose_name = 'Prélèvement (admission)'
        verbose_name_plural = 'Prélèvements (admission)'


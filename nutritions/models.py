from django.core.exceptions import ValidationError
from django.db import models

from core.models import BaseModel
from patients.models import Patient
from utilisateur.models import Utilisateur
from .constants import (
    ALLAITEMENT_CHOIX, ALIMENTATION_CONCLUSION_CHOIX,
    APPETIT_CHOICES, FREQUENCE_CHOICES,
)


# ===========================================================================
# Allaitement — OneToOne avec Patient
# ===========================================================================
class Allaitement(BaseModel):
    patient = models.OneToOneField(
        Patient, on_delete=models.CASCADE, related_name='allaitement',
        verbose_name='Patient',
    )
    type_allaitement = models.CharField(
        max_length=32, choices=ALLAITEMENT_CHOIX,
        verbose_name="Type d'allaitement",
    )
    age_allaitement_maternel_exclusif = models.PositiveSmallIntegerField(
        null=True, blank=True,
        verbose_name="Âge de l'allaitement maternel exclusif (mois)",
        help_text="Peut être vide si l'enfant a moins de 6 mois.",
    )
    frequence_allaitement = models.CharField(
        max_length=16, choices=FREQUENCE_CHOICES, blank=True,
        verbose_name="Fréquence d'allaitement par jour",
    )
    age_diversification = models.PositiveSmallIntegerField(
        null=True, blank=True,
        verbose_name='Âge de diversification (mois)',
    )
    aliment_diversification = models.TextField(
        blank=True, verbose_name='Aliments de diversification',
    )
    age_sevrage = models.PositiveSmallIntegerField(
        null=True, blank=True,
        verbose_name='Âge de sevrage (mois)',
    )
    remarque = models.TextField(blank=True, verbose_name='Remarque')
    
    cree_par = models.ForeignKey(
        Utilisateur, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='allaitement',
        verbose_name='Créé par',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Allaitement'
        verbose_name_plural = 'Allaitements'
        ordering = ['patient__numero_patient']

    def __str__(self):
        return f"Allaitement — {self.patient.numero_patient}"

    def clean(self):
        super().clean()
        if (self.age_allaitement_maternel_exclusif is not None
                and self.age_allaitement_maternel_exclusif < 0):
            raise ValidationError(
                {'age_allaitement_maternel_exclusif': 'L’âge doit être ≥ 0.'}
            )


# ===========================================================================
# Alimentation — ForeignKey vers Patient (historique par consultation)
# ===========================================================================
class Alimentation(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='alimentations',
        verbose_name='Patient',
    )
    type_alimentation = models.CharField(
        max_length=255, blank=True, verbose_name="Type d'alimentation",
    )
    aliments = models.TextField(
        blank=True, verbose_name='Aliments',
        help_text='Liste des aliments.',
    )
    description = models.TextField(
        blank=True, verbose_name="Description de l'alimentation",
    )
    frequence = models.CharField(
        max_length=16, choices=FREQUENCE_CHOICES, blank=True,
        verbose_name='Fréquence',
    )
    appetit = models.CharField(
        max_length=16, choices=APPETIT_CHOICES, blank=True,
        verbose_name='Appétit',
    )
    conclusion = models.CharField(
        max_length=16, choices=ALIMENTATION_CONCLUSION_CHOIX, blank=True,
        verbose_name='Conclusion',
    )
    cree_par = models.ForeignKey(
        Utilisateur, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='alimentation',
        verbose_name='Créé par',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Alimentation'
        verbose_name_plural = 'Alimentations'
        ordering = ['-created_at']

    def __str__(self):
        return f"Alimentation — {self.patient.numero_patient} ({self.created_at:%d/%m/%Y})"


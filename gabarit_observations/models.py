"""
Modèles M08 observations.

Trois blocs :
1. Observation initiale (standard du service) — ObservationTemplate/Instance.
2. Évolution (personnalisée patient) — EvolutionTemplate/Instance.
3. Gabarits (bibliothèque réutilisable) — Gabarit*.

Dépendances :
- M01 referentiels.Service
- M04 patients.Patient
- M10 parcours.Admission / parcours.Hospitalisation (lazy string, M10 pas encore livré)
"""
from django.db import models

from core.models import BaseModel
from patients.models import Patient
from etablissements.models import Service
from .abstracts import (
    AbstractAppareilInstance,
    AbstractAppareilTemplate,
    AbstractInstance,
    AbstractSigneCocherInstance,
    AbstractSigneCocherTemplate,
    AbstractSigneCompleterInstance,
    AbstractSigneCompleterTemplate,
    AbstractTemplate,
    AbstractTempsInstance,
    AbstractTempsTemplate,
)
from .constants import APPAREIL_CHOICES, CATEGORIE_CHOICES, TEMPS_CHOICES, TYPE_VALEUR_CHOICES


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC 3 — GABARITS (bibliothèque réutilisable)             ║
# ╚════════════════════════════════════════════════════════════╝

class GabaritTemplate(BaseModel):
    """Template 'gabarit' sans service ni patient — modèle réutilisable."""

    nom = models.CharField(max_length=200, verbose_name="Nom")
    description = models.TextField(blank=True, verbose_name="Description")
    categorie = models.CharField(
        max_length=50, choices=CATEGORIE_CHOICES, default="general",
        verbose_name="Catégorie",
    )
    est_actif = models.BooleanField(default=True, verbose_name="Actif")

    est_par_defaut = models.BooleanField(default=False, verbose_name="Par défaut")
    
    class Meta:
        ordering = ["categorie", "nom"]
        verbose_name = "Gabarit"
        verbose_name_plural = "Gabarits"

    def __str__(self):
        return f"[{self.get_categorie_display()}] {self.nom}"


class GabaritAppareil(BaseModel):
    gabarit = models.ForeignKey(
        GabaritTemplate,
        on_delete=models.CASCADE,
        related_name="appareils",
        verbose_name="Gabarit",
    )
    appareil = models.CharField(
        max_length=50, choices=APPAREIL_CHOICES, verbose_name="Appareil",
    )
    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    description = models.TextField(blank=True, verbose_name="Description")

    class Meta:
        ordering = ["ordre"]
        verbose_name = "Appareil (gabarit)"
        verbose_name_plural = "Appareils (gabarit)"
        unique_together = [("gabarit", "appareil")]

    def __str__(self):
        return f"{self.get_appareil_display()} — {self.gabarit}"


class GabaritTemps(BaseModel):
    appareil = models.ForeignKey(
        GabaritAppareil,
        on_delete=models.CASCADE,
        related_name="temps",
        verbose_name="Appareil",
    )
    nom = models.CharField(
        max_length=50, choices=TEMPS_CHOICES, verbose_name="Temps",
    )
    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    description = models.TextField(blank=True, verbose_name="Description")

    class Meta:
        ordering = ["ordre"]
        verbose_name = "Temps (gabarit)"
        verbose_name_plural = "Temps (gabarit)"
        unique_together = [("appareil", "nom")]

    def __str__(self):
        return f"{self.get_nom_display()} — {self.appareil}"


class GabaritSigneCocher(BaseModel):
    temps = models.ForeignKey(
        GabaritTemps,
        on_delete=models.CASCADE,
        related_name="signes_cocher",
        verbose_name="Temps",
    )
    nom = models.CharField(max_length=200, verbose_name="Nom")
    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    description = models.TextField(blank=True, verbose_name="Description")

    class Meta:
        ordering = ["ordre"]
        verbose_name = "Signe à cocher (gabarit)"
        verbose_name_plural = "Signes à cocher (gabarit)"

    def __str__(self):
        return f"{self.nom} — {self.temps}"


class GabaritSigneCompleter(BaseModel):
    temps = models.ForeignKey(
        GabaritTemps,
        on_delete=models.CASCADE,
        related_name="signes_completer",
        verbose_name="Temps",
    )
    nom = models.CharField(max_length=200, verbose_name="Nom")
    type_valeur = models.CharField(
        max_length=20, choices=TYPE_VALEUR_CHOICES, default="texte",
        verbose_name="Type de valeur",
    )
    options = models.JSONField(default=list, blank=True, verbose_name="Options")
    unite = models.CharField(max_length=30, blank=True, verbose_name="Unité")
    valeur_min = models.FloatField(null=True, blank=True, verbose_name="Valeur min")
    valeur_max = models.FloatField(null=True, blank=True, verbose_name="Valeur max")
    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    description = models.TextField(blank=True, verbose_name="Description")

    class Meta:
        ordering = ["ordre"]
        verbose_name = "Signe à compléter (gabarit)"
        verbose_name_plural = "Signes à compléter (gabarit)"

    def __str__(self):
        return f"{self.nom} ({self.get_type_valeur_display()}) — {self.temps}"




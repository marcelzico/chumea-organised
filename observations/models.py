"""
Modèles M08 observations.

Trois blocs :
1. Observation initiale (standard du service) — ObservationTemplate/Instance.
2. Évolution (personnalisée patient) — EvolutionTemplate/Instance.
3. Gabarits (bibliothèque réutilisable) — Gabarit*.

Dépendances :
- M01 referentiels.Service
- M04 patients.Patient
- M10 admission.Admission / admission.Hospitalisation (lazy string, M10 pas encore livré)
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
# ║  BLOC 1 — OBSERVATION INITIALE (standard du service)       ║
# ╚════════════════════════════════════════════════════════════╝

class ObservationTemplate(AbstractTemplate):
    """Template standard d'un service — partagé par tous ses patients."""

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name="observation_templates",
        verbose_name="Service",
    )

    class Meta(AbstractTemplate.Meta):
        verbose_name = "Template d'observation"
        verbose_name_plural = "Templates d'observation"
        constraints = [
            models.UniqueConstraint(
                fields=["service", "nom", "version"],
                name="unique_observation_template_version",
            ),
        ]


class ObservationAppareilTemplate(AbstractAppareilTemplate):
    template = models.ForeignKey(
        ObservationTemplate,
        on_delete=models.CASCADE,
        related_name="appareils",
        verbose_name="Template",
    )

    class Meta(AbstractAppareilTemplate.Meta):
        verbose_name = "Appareil (template observation)"
        verbose_name_plural = "Appareils (template observation)"
        unique_together = [("template", "appareil")]


class ObservationTempsTemplate(AbstractTempsTemplate):
    appareil_template = models.ForeignKey(
        ObservationAppareilTemplate,
        on_delete=models.CASCADE,
        related_name="temps",
        verbose_name="Appareil",
    )

    class Meta(AbstractTempsTemplate.Meta):
        verbose_name = "Temps (template observation)"
        verbose_name_plural = "Temps (template observation)"
        unique_together = [("appareil_template", "nom")]


class ObservationSigneCocherTemplate(AbstractSigneCocherTemplate):
    temps_template = models.ForeignKey(
        ObservationTempsTemplate,
        on_delete=models.CASCADE,
        related_name="signes_cocher",
        verbose_name="Temps",
    )

    class Meta(AbstractSigneCocherTemplate.Meta):
        verbose_name = "Signe à cocher (template observation)"
        verbose_name_plural = "Signes à cocher (template observation)"


class ObservationSigneCompleterTemplate(AbstractSigneCompleterTemplate):
    temps_template = models.ForeignKey(
        ObservationTempsTemplate,
        on_delete=models.CASCADE,
        related_name="signes_completer",
        verbose_name="Temps",
    )

    class Meta(AbstractSigneCompleterTemplate.Meta):
        verbose_name = "Signe à compléter (template observation)"
        verbose_name_plural = "Signes à compléter (template observation)"


# ---------- Instances ----------

class ObservationInstance(AbstractInstance):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="observation_instances",
        verbose_name="Patient",
    )
    template = models.ForeignKey(
        ObservationTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Template",
    )
    # Une admission = UNE observation initiale unique (contrainte métier M10).
    # OneToOneField garantit qu'on ne peut pas créer deux observations initiales
    # pour la même admission ; les évolutions ultérieures passent par
    # EvolutionInstance (FK vers Hospitalisation).
    admission = models.OneToOneField(
        "admission.Admission",
        on_delete=models.CASCADE,
        related_name="observation_initiale",
        verbose_name="Admission",
    )

    class Meta(AbstractInstance.Meta):
        verbose_name = "Observation initiale"
        verbose_name_plural = "Observations initiales"
        indexes = AbstractInstance.Meta.indexes + [
            models.Index(fields=["admission"]),
        ]


class ObservationAppareilInstance(AbstractAppareilInstance):
    instance = models.ForeignKey(
        ObservationInstance,
        on_delete=models.CASCADE,
        related_name="appareils",
        verbose_name="Instance",
    )
    appareil_template = models.ForeignKey(
        ObservationAppareilTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Appareil (template)",
    )

    class Meta(AbstractAppareilInstance.Meta):
        verbose_name = "Appareil (instance observation)"
        verbose_name_plural = "Appareils (instance observation)"

    def __str__(self):
        return f"{self.appareil_template.get_appareil_display()} — {self.instance}"


class ObservationTempsInstance(AbstractTempsInstance):
    appareil_instance = models.ForeignKey(
        ObservationAppareilInstance,
        on_delete=models.CASCADE,
        related_name="temps",
        verbose_name="Appareil (instance)",
    )
    temps_template = models.ForeignKey(
        ObservationTempsTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Temps (template)",
    )

    class Meta(AbstractTempsInstance.Meta):
        verbose_name = "Temps (instance observation)"
        verbose_name_plural = "Temps (instance observation)"

    def __str__(self):
        return f"{self.temps_template.get_nom_display()} — {self.appareil_instance}"


class ObservationSigneCocherInstance(AbstractSigneCocherInstance):
    temps_instance = models.ForeignKey(
        ObservationTempsInstance,
        on_delete=models.CASCADE,
        related_name="signes_cocher",
        verbose_name="Temps (instance)",
    )
    signe_template = models.ForeignKey(
        ObservationSigneCocherTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Signe (template)",
    )

    class Meta(AbstractSigneCocherInstance.Meta):
        verbose_name = "Signe à cocher (instance observation)"
        verbose_name_plural = "Signes à cocher (instance observation)"

    def __str__(self):
        return f"{self.signe_template.nom} : {self.get_present_display()}"


class ObservationSigneCompleterInstance(AbstractSigneCompleterInstance):
    temps_instance = models.ForeignKey(
        ObservationTempsInstance,
        on_delete=models.CASCADE,
        related_name="signes_completer",
        verbose_name="Temps (instance)",
    )
    signe_template = models.ForeignKey(
        ObservationSigneCompleterTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Signe (template)",
    )

    class Meta(AbstractSigneCompleterInstance.Meta):
        verbose_name = "Signe à compléter (instance observation)"
        verbose_name_plural = "Signes à compléter (instance observation)"

    def __str__(self):
        return f"{self.signe_template.nom} : {self.valeur_affichee}"

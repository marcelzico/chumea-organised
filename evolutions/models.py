"""
Modèles M08 observations.

Trois blocs :
1. Observation initiale (standard du service) — ObservationTemplate/Instance.
2. Évolution (personnalisée patient) — EvolutionTemplate/Instance.
3. Gabarits (bibliothèque réutilisable) — Gabarit*.

Dépendances :
- M01 referentiels.Service
- M04 patients.Patient
- M10 hospitalisation.Admission / hospitalisation.Hospitalisation (lazy string, M10 pas encore livré)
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
# ║  BLOC 2 — ÉVOLUTION (personnalisée patient)                ║
# ╚════════════════════════════════════════════════════════════╝

class EvolutionTemplate(AbstractTemplate):
    """Template d'évolution — personnalisé pour UN patient hospitalisé."""

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="evolution_templates",
        verbose_name="Patient",
    )
    hospitalisation = models.ForeignKey(
        "hospitalisation.Hospitalisation",
        on_delete=models.CASCADE,
        related_name="evolution_templates",
        null=True, blank=True,
        verbose_name="Hospitalisation",
    )

    class Meta(AbstractTemplate.Meta):
        verbose_name = "Template d'évolution"
        verbose_name_plural = "Templates d'évolution"
        constraints = [
            models.UniqueConstraint(
                fields=["patient", "nom", "version"],
                name="unique_evolution_template_version",
            ),
        ]


class EvolutionAppareilTemplate(AbstractAppareilTemplate):
    template = models.ForeignKey(
        EvolutionTemplate,
        on_delete=models.CASCADE,
        related_name="appareils",
        verbose_name="Template",
    )

    class Meta(AbstractAppareilTemplate.Meta):
        verbose_name = "Appareil (template évolution)"
        verbose_name_plural = "Appareils (template évolution)"
        unique_together = [("template", "appareil")]


class EvolutionTempsTemplate(AbstractTempsTemplate):
    appareil_template = models.ForeignKey(
        EvolutionAppareilTemplate,
        on_delete=models.CASCADE,
        related_name="temps",
        verbose_name="Appareil",
    )

    class Meta(AbstractTempsTemplate.Meta):
        verbose_name = "Temps (template évolution)"
        verbose_name_plural = "Temps (template évolution)"
        unique_together = [("appareil_template", "nom")]


class EvolutionSigneCocherTemplate(AbstractSigneCocherTemplate):
    temps_template = models.ForeignKey(
        EvolutionTempsTemplate,
        on_delete=models.CASCADE,
        related_name="signes_cocher",
        verbose_name="Temps",
    )

    class Meta(AbstractSigneCocherTemplate.Meta):
        verbose_name = "Signe à cocher (template évolution)"
        verbose_name_plural = "Signes à cocher (template évolution)"


class EvolutionSigneCompleterTemplate(AbstractSigneCompleterTemplate):
    temps_template = models.ForeignKey(
        EvolutionTempsTemplate,
        on_delete=models.CASCADE,
        related_name="signes_completer",
        verbose_name="Temps",
    )

    class Meta(AbstractSigneCompleterTemplate.Meta):
        verbose_name = "Signe à compléter (template évolution)"
        verbose_name_plural = "Signes à compléter (template évolution)"


# ---------- Instances ----------

class EvolutionInstance(AbstractInstance):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="evolution_instances",
        verbose_name="Patient",
    )
    template = models.ForeignKey(
        EvolutionTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Template",
    )
    hospitalisation = models.ForeignKey(
        "hospitalisation.Hospitalisation",
        on_delete=models.CASCADE,
        related_name="evolution_instances",
        verbose_name="Hospitalisation",
    )

    class Meta(AbstractInstance.Meta):
        verbose_name = "Évolution"
        verbose_name_plural = "Évolutions"
        indexes = AbstractInstance.Meta.indexes + [
            models.Index(fields=["hospitalisation"]),
        ]


class EvolutionAppareilInstance(AbstractAppareilInstance):
    instance = models.ForeignKey(
        EvolutionInstance,
        on_delete=models.CASCADE,
        related_name="appareils",
        verbose_name="Instance",
    )
    appareil_template = models.ForeignKey(
        EvolutionAppareilTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Appareil (template)",
    )

    class Meta(AbstractAppareilInstance.Meta):
        verbose_name = "Appareil (instance évolution)"
        verbose_name_plural = "Appareils (instance évolution)"

    def __str__(self):
        return f"{self.appareil_template.get_appareil_display()} — {self.instance}"


class EvolutionTempsInstance(AbstractTempsInstance):
    appareil_instance = models.ForeignKey(
        EvolutionAppareilInstance,
        on_delete=models.CASCADE,
        related_name="temps",
        verbose_name="Appareil (instance)",
    )
    temps_template = models.ForeignKey(
        EvolutionTempsTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Temps (template)",
    )

    class Meta(AbstractTempsInstance.Meta):
        verbose_name = "Temps (instance évolution)"
        verbose_name_plural = "Temps (instance évolution)"

    def __str__(self):
        return f"{self.temps_template.get_nom_display()} — {self.appareil_instance}"


class EvolutionSigneCocherInstance(AbstractSigneCocherInstance):
    temps_instance = models.ForeignKey(
        EvolutionTempsInstance,
        on_delete=models.CASCADE,
        related_name="signes_cocher",
        verbose_name="Temps (instance)",
    )
    signe_template = models.ForeignKey(
        EvolutionSigneCocherTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Signe (template)",
    )

    class Meta(AbstractSigneCocherInstance.Meta):
        verbose_name = "Signe à cocher (instance évolution)"
        verbose_name_plural = "Signes à cocher (instance évolution)"

    def __str__(self):
        return f"{self.signe_template.nom} : {self.get_present_display()}"


class EvolutionSigneCompleterInstance(AbstractSigneCompleterInstance):
    temps_instance = models.ForeignKey(
        EvolutionTempsInstance,
        on_delete=models.CASCADE,
        related_name="signes_completer",
        verbose_name="Temps (instance)",
    )
    signe_template = models.ForeignKey(
        EvolutionSigneCompleterTemplate,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="Signe (template)",
    )

    class Meta(AbstractSigneCompleterInstance.Meta):
        verbose_name = "Signe à compléter (instance évolution)"
        verbose_name_plural = "Signes à compléter (instance évolution)"

    def __str__(self):
        return f"{self.signe_template.nom} : {self.valeur_affichee}"


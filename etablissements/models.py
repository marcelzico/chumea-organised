from django.db import models

from core.models import BaseModel
from . import constants


class Hopital(BaseModel):
    nom = models.CharField(max_length=255, verbose_name='Nom')
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    adresse = models.CharField(max_length=255, blank=True, verbose_name='Adresse')
    telephone = models.CharField(max_length=32, blank=True, verbose_name='Téléphone')
    email = models.EmailField(blank=True, verbose_name='Email')

    class Meta(BaseModel.Meta):
        verbose_name = 'Hôpital'
        verbose_name_plural = 'Hôpitaux'

    def __str__(self):
        return f"{self.code} — {self.nom}"

    @property
    def nom_complet(self):
        return f"{self.hopital.code} → {self.nom}"
    

class Service(BaseModel):
    hopital = models.ForeignKey(
        Hopital, on_delete=models.CASCADE, related_name='services',
        verbose_name='Hôpital',
    )
    nom = models.CharField(max_length=255, verbose_name='Nom')
    code = models.CharField(max_length=32, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')

    class Meta(BaseModel.Meta):
        verbose_name = 'Service'
        verbose_name_plural = 'Services'
        constraints = [
            models.UniqueConstraint(
                fields=['hopital', 'code'], name='unique_service_code_par_hopital'
            ),
            models.UniqueConstraint(fields=['code'], name='unique_service_code'),
        ]


    def __str__(self):
        return f"{self.nom} ({self.hopital.code})"


class Unite(BaseModel):
    """Unité fonctionnelle d'un service (ex. Pédiatrie A, Réanimation néonatale)."""
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE,
        related_name='unites', verbose_name='Service',
    )
    nom = models.CharField(max_length=128, verbose_name='Nom')
    code = models.CharField(max_length=32, blank=True, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')

    class Meta(BaseModel.Meta):
        verbose_name = 'Unité'
        verbose_name_plural = 'Unités'
        ordering = ['service', 'nom']
        constraints = [
            models.UniqueConstraint(
                fields=['service', 'nom'],
                name='unique_unite_nom_par_service',
            ),
        ]

    def __str__(self):
        return f"{self.nom} ({self.service.nom})"


class Chambre(BaseModel):
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, related_name='chambres',
        verbose_name='Service',
    )
    numero = models.CharField(max_length=32, verbose_name='Numéro')
    etage = models.CharField(max_length=16, blank=True, verbose_name='Étage')
    capacite = models.PositiveSmallIntegerField(default=1, verbose_name='Capacité')

    class Meta(BaseModel.Meta):
        verbose_name = 'Chambre'
        verbose_name_plural = 'Chambres'
        constraints = [
            models.UniqueConstraint(
                fields=['service', 'numero'], name='unique_chambre_numero_par_service'
            )
        ]

    def __str__(self):
        return f"Chambre {self.numero} — {self.service.nom}"

    @property
    def nom_complet(self):
        return f"{self.service.nom} → Chambre {self.numero}"
    

class Materiel(BaseModel):
    nom = models.CharField(max_length=255, verbose_name='Nom')
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')
    quantite = models.PositiveIntegerField(default=0, verbose_name='Quantité')

    class Meta(BaseModel.Meta):
        verbose_name = 'Matériel'
        verbose_name_plural = 'Matériels'

    def __str__(self):
        return f"{self.code} — {self.nom}"


class StatutLit(BaseModel):
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    libelle = models.CharField(max_length=64, verbose_name='Libellé')
    statut = models.CharField(
        max_length=16,
        choices=constants.STATUT_LIT_CHOICES,
        default='libre',
        verbose_name='Statut',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Statut de lit'
        verbose_name_plural = 'Statuts de lit'

    def __str__(self):
        return self.libelle


class Lit(BaseModel):
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE,
        related_name='lits', verbose_name='Service',
    )
    chambre = models.ForeignKey(
        Chambre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='lits', verbose_name='Chambre',
    )
    nom = models.CharField(max_length=32, verbose_name='Numéro de lit')
    statut = models.ForeignKey(
        StatutLit, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='lits', verbose_name='Statut',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Lit'
        verbose_name_plural = 'Lits'
        ordering = ['service', 'chambre', 'nom']
        constraints = [
            models.UniqueConstraint(
                fields=['service', 'chambre', 'nom'],
                name='unique_lit_par_chambre',
            ),
        ]

    def __str__(self):
        return f"Lit {self.nom} — {self.service.nom}"

    @property
    def patient_affecte(self):
        """Patient actuellement affecté (via hospitalisation active)."""
        hosp = self.hospitalisations.filter(date_heure_sortie__isnull=True).first()
        return hosp.patient if hosp else None

    @property
    def est_occupe(self):
        """True si une hospitalisation active référence ce lit."""
        return self.hospitalisations.filter(date_heure_sortie__isnull=True).exists()


class Module(BaseModel):
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    nom = models.CharField(max_length=255, verbose_name='Nom')
    description = models.TextField(blank=True, verbose_name='Description')
    actif = models.BooleanField(default=True, verbose_name='Actif')

    class Meta(BaseModel.Meta):
        verbose_name = 'Module'
        verbose_name_plural = 'Modules'

    def __str__(self):
        return f"{self.code} — {self.nom}"


class Action(BaseModel):
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    nom = models.CharField(max_length=255, verbose_name='Nom')
    description = models.TextField(blank=True, verbose_name='Description')

    class Meta(BaseModel.Meta):
        verbose_name = 'Action'
        verbose_name_plural = 'Actions'

    def __str__(self):
        return self.code


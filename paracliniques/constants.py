"""
Constantes du module M11 — app actes (version remaniée).
"""

# ---------------------------------------------------------------------------
# Examens
# ---------------------------------------------------------------------------
TYPE_EXAMEN_CHOICES = [
    ('biologie', 'Biologie'),
    ('imagerie', 'Imagerie'),
    ('microbiologie', 'Microbiologie'),
    ('anatomopathologie', 'Anatomopathologie'),
    ('exploration', 'Exploration fonctionnelle'),
]

STATUT_EXAMEN_CHOICES = [
    ('prescrit', 'Prescrit'),
    ('en_cours', 'En cours'),
    ('realise', 'Réalisé'),
    ('valide', 'Validé'),
    ('annule', 'Annulé'),
]

TYPE_PRELEVEMENT_CHOICES = [
    ('sanguin', 'Prélèvement sanguin'),
    ('urinaire', 'Prélèvement urinaire'),
    ('biopsie', 'Biopsie'),
    ('ponction', 'Ponction'),
    ('ecouvillonnage', 'Écouvillonnage'),
    ('autre', 'Autre'),
]

INTERPRETATION_CHOICES = [
    ('normal', 'Normal'),
    ('anormal_bas', 'Anormal (bas)'),
    ('anormal_haut', 'Anormal (haut)'),
    ('indetermine', 'Indéterminé'),
    ('non_applicable', 'Non applicable'),
]


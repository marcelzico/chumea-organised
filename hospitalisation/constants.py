"""
Constantes du module M10 parcours — version remaniée.
"""

# ---------------------------------------------------------------------------
# Mouvement patient
# ---------------------------------------------------------------------------
TYPE_MOUVEMENT_CHOICES = [
    ('admission', 'Admission'),
    ('transfert_service', 'Transfert de service'),
    ('transfert_chambre', 'Transfert de chambre'),
    ('transfert_lit', 'Transfert de lit'),
    ('sortie', 'Sortie'),
    ('deces', 'Décès'),
]

# ---------------------------------------------------------------------------
# Sortie
# ---------------------------------------------------------------------------
TYPE_SORTIE_CHOICES = [
    ('guerison', 'Guérison'),
    ('amelioration', 'Amélioration'),
    ('transfert', 'Transfert'),
    ('evacuation', 'Évacuation'),
    ('deces', 'Décès'),
    ('contre_avis', 'Sortie contre avis médical'),
    ('fuite', 'Fuite'),
]

# ---------------------------------------------------------------------------
# Décès
# ---------------------------------------------------------------------------
CAUSE_DECES_CHOICES = [
    ('naturelle', 'Naturelle'),
    ('accidentelle', 'Accidentelle'),
    ('violente', 'Violente'),
    ('indeterminee', 'Indéterminée'),
]

MANOEUVRE_REANIMATION_CHOICES = [
    ('rcp', 'RCP (compressions thoraciques)'),
    ('ventilation', 'Ventilation artificielle'),
    ('intubation', 'Intubation'),
    ('defibrillation', 'Défibrillation'),
    ('adrenaline', 'Adrénaline'),
    ('amine', 'Amines vasopressives'),
    ('perfusion', 'Perfusion de remplissage'),
    ('autre', 'Autre'),
]


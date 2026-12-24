"""
Constantes du module M08 observations.

Convention socle : ces constantes sont partagées par les abstracts,
les modèles, les formulaires et les vues. Ne pas dupliquer.

Note : les `choices` ne sont pas contraints en base de données.
Ajouter/modifier des choix ne nécessite AUCUNE migration.
"""

# ---------------------------------------------------------------------------
# Instances
# ---------------------------------------------------------------------------
STATUT_CHOICES = [
    ("en_cours", "En cours"),
    ("termine", "Terminé"),
    ("valide", "Validé"),
]

PRESENT_CHOICES = [
    ("present", "Présent"),
    ("absent", "Absent"),
    ("non_evalue", "Non évalué"),
    ("normal", "Normal"),
    ("anormal", "Anormal"),
    ("augmente", "Augmenté"),
    ("diminue", "Diminué"),
]

TYPE_VALEUR_CHOICES = [
    ("texte", "Texte"),
    ("nombre", "Nombre"),
    ("choix", "Choix unique"),
    ("echelle", "Échelle"),
]

# ---------------------------------------------------------------------------
# Templates / Gabarits — Appareils
# ---------------------------------------------------------------------------
APPAREIL_CHOICES = [
    # ── Appareils classiques ──
    ("digestif", "Digestif"),
    ("respiratoire", "Respiratoire"),
    ("cardiovasculaire", "Cardiovasculaire"),
    ("neurologique", "Neurologique"),
    ("urinaire", "Urinaire"),
    ("orl", "ORL"),
    ("gynecologique", "Gynécologique"),
    ("osteoarticulaire", "Ostéo-articulaire"),
    ("cutane", "Cutané / Dermatologique"),
    ("psychiatrique", "Psychiatrique"),
    ("endocrinien", "Endocrinien"),
    ("hematologique", "Hématologique"),
    ("infectieux", "Infectieux"),
    ("nutritionnel", "Nutritionnel"),

    # ── Examens transverses ──
    ("signes_generaux", "Signes généraux"),
    ("signes_fonctionnels", "Signes fonctionnels"),
    ("parametres_vitaux", "Paramètres vitaux"),
    ("mesures_anthropometriques", "Mesures anthropométriques"),
    ("etat_general", "État général"),
    ("hydratation", "Hydratation"),

    # ── Autres ──
    ("autre", "Autre"),
]

# ---------------------------------------------------------------------------
# Templates / Gabarits — Temps
# ---------------------------------------------------------------------------
TEMPS_CHOICES = [
    # ── Temps sémiologiques classiques ──
    ("inspection", "Inspection"),
    ("palpation", "Palpation"),
    ("percussion", "Percussion"),
    ("auscultation", "Auscultation"),

    # ── Examen neurologique ──
    ("paires_craniennes", "Paires crâniennes"),
    ("coordination", "Coordination"),
    ("marche", "Marche"),
    ("sensibilite", "Sensibilité"),
    ("motricite", "Motricité"),
    ("reflexes", "Réflexes"),
    ("tonus", "Tonus"),
    ("conscience", "Conscience / État mental"),

    # ── Examens transverses (à choisir comme temps pour créer les signes) ──
    ("signe_general", "Signes généraux"),
    ("signe_fonctionnel", "Signes fonctionnels"),
    ("mesure_antropometrique", "Mesure anthropométrique"),
    ("parametres_vitaux", "Paramètres vitaux"),

    # ── Autres ──
    ("autre", "Autre"),
]

# ---------------------------------------------------------------------------
# Templates / Gabarits — Types & catégories
# ---------------------------------------------------------------------------
TYPE_TEMPLATE_CHOICES = [
    ("initial", "Observation initiale"),
    ("evolution", "Évolution"),
]

CATEGORIE_CHOICES = [
    ("cardiologie", "Cardiologie"),
    ("pediatrie", "Pédiatrie"),
    ("digestif", "Digestif"),
    ("respiratoire", "Respiratoire"),
    ("neurologie", "Neurologie"),
    ("orl", "ORL"),
    ("urinaire", "Urinaire"),
    ("urgences", "Urgences"),
    ("reanimation", "Réanimation"),
    ("neonatologie", "Néonatologie"),
    ("maternite", "Maternité"),
    ("infectiologie", "Infectiologie"),
    ("endocrinologie", "Endocrinologie"),
    ("hematologie", "Hématologie"),
    ("nutrition", "Nutrition"),
    ("general", "Général"),
    ("autre", "Autre"),
]

# ---------------------------------------------------------------------------
# Configuration M10 (parcours.Admission / parcours.Hospitalisation)
# ---------------------------------------------------------------------------
CHAMP_DECISION_ADMISSION = "type_admission"
DECISION_HOSPITALISATION = "hospitalisation"
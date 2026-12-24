"""Tests des modèles M10 — parcours (version remaniée, 8 modèles)."""
import uuid

from django.test import TestCase
from django.utils import timezone

from patients.models import Patient
from etablissements.models import Chambre, Hopital, Service, StatutLit
from consultations.models import Visite

from ..models import (
    Deces, Hospitalisation,
    Lit, MouvementPatient, Sortie, Unite,
)
from admission.models import Admission, EpisodeATU

class BaseParcoursTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hopital = Hopital.objects.create(nom='CHU Mère-Enfant', code='CHUMEA')
        cls.service = Service.objects.create(
            hopital=cls.hopital, nom='Pédiatrie', code='PED',
        )
        cls.chambre = Chambre.objects.create(
            service=cls.service, numero='101', capacite=2,
        )
        cls.statut_libre = StatutLit.objects.create(
            code='LIBRE', libelle='Libre', statut='libre',
        )
        cls.statut_occupe = StatutLit.objects.create(
            code='OCCUPE', libelle='Occupé', statut='occupe',
        )
        cls.unite = Unite.objects.create(
            service=cls.service, nom='Pédiatrie A', code='PEDA',
        )
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )
        # Visite simplifiée — adapter selon le modèle réel de consultations.Visite
        cls.visite = Visite.objects.create(patient=cls.patient)


class HospitalisationTest(BaseParcoursTestCase):
    def test_creation_et_active(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        self.assertTrue(h.est_active())
        self.assertIsNone(h.date_heure_sortie)

    def test_clean_une_seule_active_par_admission(self):
        from django.core.exceptions import ValidationError
        ad = Admission.objects.create(patient=self.patient)
        Hospitalisation.objects.create(admission=ad, patient=self.patient)
        h2 = Hospitalisation(admission=ad, patient=self.patient)
        with self.assertRaises(ValidationError):
            h2.clean()

    def test_str(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        self.assertIn('PAT-2026-000001', str(h))


class MouvementPatientTest(BaseParcoursTestCase):
    def test_creation(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        m = MouvementPatient.objects.create(
            hospitalisation=h, type_mouvement='transfert_service',
            nouvelle_unite=self.unite,
        )
        self.assertEqual(m.get_type_mouvement_display(), 'Transfert de service')
        self.assertEqual(m.nouvelle_unite, self.unite)


class SortieTest(BaseParcoursTestCase):
    def test_creation(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        s = Sortie.objects.create(
            patient=self.patient, hospitalisation=h, admission=ad,
            type_sortie='amelioration',
        )
        self.assertEqual(s.get_type_sortie_display(), 'Amélioration')
        self.assertIn('Sortie', str(s))


class DecesTest(BaseParcoursTestCase):
    def test_creation_avec_hospitalisation(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        d = Deces.objects.create(
            patient=self.patient, hospitalisation=h,
            cause_directe='Arrêt cardio-respiratoire',
        )
        self.assertIn('Décès', str(d))

    def test_creation_avec_episode_atu(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        d = Deces.objects.create(
            patient=self.patient, episode_atu=ep,
            cause_directe='Traumatisme crânien',
        )
        self.assertEqual(d.episode_atu, ep)

    def test_clean_au_moins_un_lien(self):
        from django.core.exceptions import ValidationError
        d = Deces(patient=self.patient, cause_directe='X')
        with self.assertRaises(ValidationError):
            d.clean()

    def test_manoeuvres_choisies_json(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        d = Deces.objects.create(
            patient=self.patient, hospitalisation=h,
            cause_directe='X',
            manoeuvres_choisies=['rcp', 'intubation'],
        )
        self.assertEqual(d.manoeuvres_choisies, ['rcp', 'intubation'])

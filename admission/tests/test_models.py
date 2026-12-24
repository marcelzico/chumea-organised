"""Tests des modèles M10 — parcours (version remaniée, 8 modèles)."""
import uuid

from django.test import TestCase
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from patients.models import Patient
from etablissements.models import Chambre, Hopital, Service, StatutLit, Unite
from consultations.models import Visite

from admission.models import (
    Admission, EpisodeATU
)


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


class UniteTest(BaseParcoursTestCase):
    def test_creation(self):
        self.assertEqual(self.unite.nom, 'Pédiatrie A')
        self.assertIn('Pédiatrie A', str(self.unite))

    def test_unique_par_service(self):
        with self.assertRaises(IntegrityError):
            Unite.objects.create(service=self.service, nom='Pédiatrie A')


class EpisodeATUTest(BaseParcoursTestCase):
    def test_creation(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        self.assertIsInstance(ep.id, uuid.UUID)
        self.assertEqual(ep.statut_episode, 'en_cours')
        self.assertIsNone(ep.date_heure_cloture)

    def test_str_avec_patient(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        self.assertIn('PAT-2026-000001', str(ep))

    def test_str_anonyme(self):
        ep = EpisodeATU.objects.create(patient_anonyme=True)
        self.assertIn('anonyme', str(ep))

    def test_patient_via_visite(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        self.assertEqual(ep.patient, self.patient)

    def test_patient_absent_si_anonyme(self):
        ep = EpisodeATU.objects.create(patient_anonyme=True)
        self.assertIsNone(ep.patient)

    def test_clean_visite_requise(self):
        ep = EpisodeATU(patient_anonyme=False)
        with self.assertRaises(ValidationError):
            ep.clean()

    def test_clean_anonyme_ok(self):
        ep = EpisodeATU(patient_anonyme=True)
        ep.clean()  # ne doit pas lever

    def test_duree_calcul_automatique(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        self.assertIsNone(ep.duree_calcul_automatique)
        ep.clore()
        ep.refresh_from_db()
        self.assertIsNotNone(ep.duree_calcul_automatique)


class AdmissionTest(BaseParcoursTestCase):
    def test_numero_admission_auto(self):
        ad = Admission.objects.create(patient=self.patient)
        year = timezone.now().year
        self.assertTrue(ad.numero_admission.startswith(f'ADM-{year}-'))
        self.assertEqual(len(ad.numero_admission.split('-')[-1]), 6)

    def test_numero_admission_sequentiel(self):
        a1 = Admission.objects.create(patient=self.patient)
        a2 = Admission.objects.create(patient=self.patient)
        seq1 = int(a1.numero_admission.split('-')[-1])
        seq2 = int(a2.numero_admission.split('-')[-1])
        self.assertEqual(seq2, seq1 + 1)

    def test_admission_sans_episode_atu(self):
        """Admission directe — sans épisode ATU (nouvelle flexibilité)."""
        ad = Admission.objects.create(patient=self.patient, episode_atu=None)
        self.assertIsNone(ad.episode_atu)
        self.assertIsNone(ad.visite)

    def test_admission_avec_episode_atu(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        ad = Admission.objects.create(patient=self.patient, episode_atu=ep)
        self.assertEqual(ad.visite, self.visite)

    def test_str(self):
        ad = Admission.objects.create(patient=self.patient)
        self.assertIn(ad.numero_admission, str(ad))
        self.assertIn('PAT-2026-000001', str(ad))


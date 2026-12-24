"""Tests des workflows M10 — parcours."""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from patients.models import Patient
from etablissements.models import Chambre, Hopital, Service, StatutLit
from consultations.models import Visite

from admission.models import (
    Admission, EpisodeATU
)


class BaseWorkflowTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hopital = Hopital.objects.create(nom='CHU', code='CHU')
        cls.service = Service.objects.create(hopital=cls.hopital, nom='Pédiatrie', code='PED')
        cls.chambre = Chambre.objects.create(service=cls.service, numero='101', capacite=2)
        cls.statut_libre = StatutLit.objects.create(code='LIBRE', libelle='Libre', statut='libre')
        cls.statut_occupe = StatutLit.objects.create(code='OCCUPE', libelle='Occupé', statut='occupe')
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )
        cls.visite = Visite.objects.create(patient=cls.patient)


class EpisodeATUWorkflowTest(BaseWorkflowTestCase):
    def test_clore(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        self.assertEqual(ep.statut_episode, 'en_cours')
        ep.clore()
        ep.refresh_from_db()
        self.assertEqual(ep.statut_episode, 'cloture')
        self.assertIsNotNone(ep.date_heure_cloture)

    def test_clore_idempotent(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        ep.clore()
        date1 = ep.date_heure_cloture
        ep.clore()
        ep.refresh_from_db()
        self.assertEqual(ep.date_heure_cloture, date1)


class AdmissionWorkflowTest(BaseWorkflowTestCase):
    def test_valider(self):
        ad = Admission.objects.create(patient=self.patient)
        self.assertEqual(ad.statut, 'brouillon')
        ad.valider()
        ad.refresh_from_db()
        self.assertEqual(ad.statut, 'valide')
        self.assertIsNotNone(ad.date_heure_validation)

    def test_valider_idempotent(self):
        ad = Admission.objects.create(patient=self.patient)
        ad.valider()
        date1 = ad.date_heure_validation
        ad.valider()
        ad.refresh_from_db()
        self.assertEqual(ad.date_heure_validation, date1)


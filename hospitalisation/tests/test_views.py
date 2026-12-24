"""Tests des vues web M10 — parcours."""
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient
from etablissements.models import Hopital, Service, StatutLit
from consultations.models import Visite

from ..models import Admission, EpisodeATU, Hospitalisation, Lit

User = get_user_model()


class BaseViewTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username='u', password='p')
        cls.hopital = Hopital.objects.create(nom='CHU', code='CHU')
        cls.service = Service.objects.create(hopital=cls.hopital, nom='Pédiatrie', code='PED')
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )
        cls.visite = Visite.objects.create(patient=cls.patient)

    def setUp(self):
        self.client.force_login(self.user)


class LoginRequiredTest(BaseViewTestCase):
    def test_atu_liste_requires_login(self):
        self.client.logout()
        r = self.client.get(reverse('parcours_web:atu_liste'))
        self.assertEqual(r.status_code, 302)

    def test_admission_liste_requires_login(self):
        self.client.logout()
        r = self.client.get(reverse('parcours_web:admission_liste'))
        self.assertEqual(r.status_code, 302)


class HospitalisationViewsTest(BaseViewTestCase):
    def test_sortir(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        r = self.client.post(reverse('parcours_web:hospitalisation_sortir', args=[h.pk]))
        self.assertEqual(r.status_code, 302)
        h.refresh_from_db()
        self.assertIsNotNone(h.date_heure_sortie)

    def test_creation_duas_lit(self):
        ad = Admission.objects.create(patient=self.patient)
        r = self.client.post(
            reverse('parcours_web:hospitalisation_create_from_admission', args=[ad.pk]),
            {
                'admission': ad.pk,
                'patient': self.patient.pk,
                'date_heure_entree': '2026-03-15T11:00',
            },
        )
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Hospitalisation.objects.count(), 1)


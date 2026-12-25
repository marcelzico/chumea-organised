from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase

from patients.models import Patient
from nutritions.models import (
    Allaitement, Alimentation
)


def _patient(numero='PAT-TEST-000001'):
    return Patient.objects.create(
        numero_patient=numero, nom='Test', prenom='Patient',
        genre='M', date_naissance=date(2020, 1, 1),
    )


class AllaitementTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        a = Allaitement.objects.create(
            patient=self.patient, type_allaitement='maternel_exclusif',
        )
        self.assertIn(self.patient.numero_patient, str(a))

    def test_one_to_one(self):
        Allaitement.objects.create(patient=self.patient, type_allaitement='maternel_exclusif')
        with self.assertRaises(Exception):
            Allaitement.objects.create(patient=self.patient, type_allaitement='mixte')

    def test_soft_delete(self):
        a = Allaitement.objects.create(patient=self.patient, type_allaitement='maternel_exclusif')
        a.delete()
        self.assertFalse(Allaitement.objects.filter(pk=a.pk).exists())
        self.assertTrue(Allaitement.all_objects.filter(pk=a.pk).exists())


class AlimentationTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        a = Alimentation.objects.create(
            patient=self.patient, type_alimentation='Diversifiée',
        )
        self.assertIn(self.patient.numero_patient, str(a))

    def test_plusieurs_par_patient(self):
        Alimentation.objects.create(patient=self.patient, type_alimentation='A')
        Alimentation.objects.create(patient=self.patient, type_alimentation='B')
        self.assertEqual(self.patient.alimentations.count(), 2)


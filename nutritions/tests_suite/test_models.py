from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from patients.models import Patient
from nutritions.models import (
    Alimentation
)


def _patient(numero='PAT-TEST-000001', **kwargs):
    defaults = {
        'numero_patient': numero,
        'nom': 'Test',
        'prenom': 'Patient',
        'genre': 'M',
        'date_naissance': date(2020, 1, 1),
    }
    defaults.update(kwargs)
    return Patient.objects.create(**defaults)


class AlimentationTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        a = Alimentation.objects.create(
            patient=self.patient, type_alimentation='maternel',
            date_evaluation=date(2026, 1, 1),
        )
        self.assertIn(self.patient.numero_patient, str(a))
        self.assertIn('Allaitement', str(a))

    def test_soft_delete(self):
        a = Alimentation.objects.create(
            patient=self.patient, type_alimentation='maternel',
            date_evaluation=date(2026, 1, 1),
        )
        a.delete()
        self.assertFalse(Alimentation.objects.filter(pk=a.pk).exists())
        self.assertTrue(Alimentation.all_objects.filter(pk=a.pk).exists())
        a.restore()
        self.assertTrue(Alimentation.objects.filter(pk=a.pk).exists())

    def test_ordering_date_desc(self):
        Alimentation.objects.create(patient=self.patient, type_alimentation='maternel', date_evaluation=date(2026, 1, 1))
        Alimentation.objects.create(patient=self.patient, type_alimentation='artificiel', date_evaluation=date(2026, 2, 1))
        dates = list(Alimentation.objects.values_list('date_evaluation', flat=True))
        self.assertEqual(dates[0], date(2026, 2, 1))


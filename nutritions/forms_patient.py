from django import forms

from core.forms import BootstrapFormMixin
from patients.models import Patient
from .models import Allaitement, Alimentation


# ===========================================================================
# Formulaires dédiés « depuis fiche patient » (patient fixé par l'URL)
# — PAS de champ 'patient' : il est injecté par la vue
# ===========================================================================
class AllaitementPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Allaitement
        fields = [
            'type_allaitement',
            'age_allaitement_maternel_exclusif', 'frequence_allaitement',
            'age_diversification', 'aliment_diversification',
            'age_sevrage', 'remarque',
        ]
        widgets = {
            'aliment_diversification': forms.Textarea(attrs={'rows': 2}),
            'remarque': forms.Textarea(attrs={'rows': 2}),
        }


class AlimentationPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Alimentation
        fields = [
            'type_alimentation', 'aliments', 'description',
            'frequence', 'appetit', 'conclusion',
        ]
        widgets = {
            'aliments': forms.Textarea(attrs={'rows': 2}),
            'description': forms.Textarea(attrs={'rows': 2}),
        }


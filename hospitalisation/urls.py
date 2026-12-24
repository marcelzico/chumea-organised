"""
URLs API DRF — hospitalisation.
Préfixe : /api/hospitalisation/

Endpoints :
- /api/hospitalisation/hospitalisations/               (CRUD + POST /<id>/sortir/)
- /api/hospitalisation/lits/                           (CRUD)
- /api/hospitalisation/mouvements/                     (CRUD)
- /api/hospitalisation/sorties/                        (CRUD)
- /api/hospitalisation/deces/                          (CRUD)
"""
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('hospitalisations', views.HospitalisationViewSet, basename='hospitalisation')
router.register('mouvements', views.MouvementPatientViewSet, basename='mouvement')
router.register('sorties', views.SortieViewSet, basename='sortie')
router.register('deces', views.DecesViewSet, basename='deces')

urlpatterns = router.urls
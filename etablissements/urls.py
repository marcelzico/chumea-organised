from rest_framework.routers import DefaultRouter

from .views import (
    HopitalViewSet, ServiceViewSet, ChambreViewSet, MaterielViewSet,
    StatutLitViewSet, UniteViewSet, LitViewSet,
    ModuleViewSet, ActionViewSet,
)

router = DefaultRouter()
router.register('hopitaux', HopitalViewSet, basename='hopital')
router.register('services', ServiceViewSet, basename='service')
router.register('chambres', ChambreViewSet, basename='chambre')
router.register('materiels', MaterielViewSet, basename='materiel')
router.register('statuts-lit', StatutLitViewSet, basename='statut-lit')
router.register('modules', ModuleViewSet, basename='module')
router.register('actions', ActionViewSet, basename='action')
router.register('unites', UniteViewSet, basename='unite')
router.register('lits', ActionViewSet, basename='lit')

urlpatterns = router.urls


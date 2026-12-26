"""
URL configuration for chumea project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API ENDPOINT
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/auth/', include('utilisateur.urls_api')),
    path('api/etablissements/', include('etablissements.urls')),
    path('api/permissions/', include('permissions.urls')),
    path('api/geographie/', include('geographie.urls')),
    path('api/patients/', include('patients.urls')),
    
    
    # CRUD / ADMINISTRATOR SIDE
    
    path('nutritions/', include('nutritions.urls_web', namespace='nutritions_web')),
    path('vaccinations/', include('vaccinations.urls_web', namespace='vaccinations_web')),
    path('developpement/', include('developpement.urls_web', namespace='developpement_web')),    
    path('social/', include('social.urls_web', namespace='social_web')),    
    path('diagnostics/', include('diagnostics.urls_web', namespace='diagnostics_web')),    
    path('gabarit_observations/', include('gabarit_observations.urls_bulk', namespace='gabarit_observations_bulk')),    
    path('observations/', include('observations.urls_web', namespace='observations_web')), # côté clinique aussi
    path('observations/', include('observations.urls_bulk', namespace='observations_bulk')),    
    path('evolutions/', include('evolutions.urls_web', namespace='evolutions_web')),   # côté clinique aussi
    path('evolutions/', include('evolutions.urls_bulk', namespace='evolutions_bulk')),    
    path('paracliniques/', include('paracliniques.urls_web', namespace='paracliniques_web')),    
    path('traitements/', include('traitements.urls_web', namespace='traitements_web')),
    path('antecedents/', include('antecedents.urls_web', namespace='antecedents_web')),
    path('obstetrique/', include('obstetrique.urls_web', namespace='obstetrique_web')),    
    path('hospitalisation/', include('hospitalisation.urls_web', namespace='hospitalisation_web')),
    path('admission/', include('admission.urls_web', namespace='admission_web')),
    path('consultations/', include('consultations.urls_web', namespace='consultations_web')),
    path('consutlations/', include('consultations.urls_patient', namespace='consultations_patient')),
    path('etablissements/', include('etablissements.urls_web')),
    path('utilisateurs/', include('utilisateur.urls_web', namespace='utilisateur_web')),
    path('geographie/', include('geographie.urls_web', namespace='geographie_web')),
    path('permissions/', include('permissions.urls_web', namespace='permissions_web')),

    
    # PATIENT / CLINICAL SIDE 
    path('obstetrique/', include('obstetrique.urls_patient', namespace='obstetrique_patient')),    
    path('hospitalisation/', include('hospitalisation.urls_patient', namespace='hospitalisation_patient')),
    path('admission/', include('admission.urls_patient', namespace='admission_patient')),
    path('nutritions/', include('nutritions.urls_patient', namespace='nutritions_patient')),    
    path('vaccinations/', include('vaccinations.urls_patient', namespace='vaccinations_patient')),    
    path('developpement/', include('developpement.urls_patient', namespace='developpement_patient')),    
    path('social/', include('social.urls_patient', namespace='social_patient')),    
    path('diagnostics/', include('diagnostics.urls_patient', namespace='diagnostics_patient')),    
    path('paracliniques/', include('paracliniques.urls_patient', namespace='paracliniques_patient')),    
    path('traitements/', include('traitements.urls_patient', namespace='traitements_patient')),    


    path('patients/', include('patients.urls_web', namespace='patients_web')),

    # Accueil / auth
    path('', include('utilisateur.urls')),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
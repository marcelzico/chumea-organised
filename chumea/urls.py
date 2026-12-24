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
    
        # API
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/auth/', include('utilisateur.urls_api')),
    path('api/etablissements/', include('etablissements.urls')),
    path('api/permissions/', include('permissions.urls')),
    path('api/geographie/', include('geographie.urls')),
    path('api/patients/', include('patients.urls')),
    path('consultations/', include('consultations.urls_web', namespace='consultations_web')),



    path('consutlations/', include('consultations.urls_patient', namespace='consultations_patient')),
    path('etablissements/', include('etablissements.urls_web')),
    path('utilisateurs/', include('utilisateur.urls_web', namespace='utilisateur_web')),
    path('geographie/', include('geographie.urls_web', namespace='geographie_web')),
    path('permissions/', include('permissions.urls_web', namespace='permissions_web')),




    path('patients/', include('patients.urls_web', namespace='patients_web')),

    # Accueil / auth
    path('', include('utilisateur.urls')),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
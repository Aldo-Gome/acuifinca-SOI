from django.contrib import admin
from django.urls import path, include
# IMPORTANTE: Importa la vista de registro
from acuiapp.views import SignUpView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Ruta para el registro (ANTES del include de auth)
    path('accounts/signup/', SignUpView.as_view(), name='signup'),

    # Rutas de login/logout estándar
    path('accounts/', include('django.contrib.auth.urls')),

    path('', include('acuiapp.urls')),
    path('panel/', include('acuiapp.urls')),
]

from django.urls import path
from . import views

urlpatterns = [
    # Menú principal
    path('', views.menuPrincipal, name='menuPrincipal'),

    # CRUD de peces
    path('crear/', views.crearPez, name='crearPez'),
    path('pez/<int:pez_id>/marcar/', views.marcar_para_exportacion, name='marcar_para_exportacion'),
    path('listar/', views.listar_peces, name='listarPeces'),
    path('editar/<int:pez_id>/', views.editarPez, name='editarPez'),
    path('eliminar/<int:pez_id>/', views.eliminarPez, name='eliminarPez'),

    # Clasificación y estado
    path('clasificar/', views.clasificarPorAgua, name='clasificarPorAgua'),
    path('listarMuertos/', views.listarPecesMuertos, name='listarPecesMuertos'),

    # Registro de muerte con motivo
    path('registrar-muerte/', views.registrar_muerte, name='registrar_muerte'),

    # Registro de motivo para peces ya muertos
    path('registrar-motivo/', views.registrarMotivoMuerte, name='registrarMotivoMuerte'),
    path('historial-muertes/', views.historialMuertes, name='historialMuertes'),

    # Exportación
    path('peces/', views.listar_peces, name='listar_peces'),
    path('pez/exportar/<int:pez_id>/', views.marcar_para_exportacion, name='marcar_para_exportacion'),
    path('colaExportacion/', views.colaExportacion, name='colaExportacion'),
    path('cola-exportacion/', views.cola_exportacion_view, name='cola_exportacion'),
    path('exportar-pez/<int:pez_id>/', views.exportar_pez, name='exportar_pez'),
    path('confirmacion-exportacion/', views.confirmacion_exportacion, name='confirmacion_exportacion'),
    path('historialExportaciones/', views.historialExportaciones, name='historialExportaciones'),

    # Estanques
    path('agregar-estanque/', views.agregar_estanque, name='agregar_estanque'),
    path('estanques/clasificar/', views.clasificarPorAgua, name='clasificarPorAgua'),
    path('estanques/eliminar/<int:estanque_id>/', views.eliminar_estanque, name='eliminar_estanque'),

    # Temperatura
    path('temperatura/', views.controlTemperatura, name='controlTemperatura'),

    #Nuevas funciones
    path('distribucion/', views.distribucion_estanques, name='distribucion_estanques'),
    path('reasignacion/', views.reasignacion_estanques, name='reasignacionEstanque')
]

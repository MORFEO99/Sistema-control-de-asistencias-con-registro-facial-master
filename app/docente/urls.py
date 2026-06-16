from django.urls import path
from . import views

app_name = 'docente'

urlpatterns = [
    path('', views.perfil, name='perfil'),
    path('clases-asignadas/', views.asignacionMaterias, name='asignacion'),
    # Nueva ruta para pasar lista (asistencia) desde el módulo docente
    path('tomar-asistencia/<int:asignacion_id>/', views.tomar_asistencia_docente, name='tomar_asistencia'),
]
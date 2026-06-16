from django.urls import path
from . import views

urlpatterns = [
    path('asistencia/<int:asignacion_id>/', views.tomar_asistencia, name='tomar_asistencia'),
    
]
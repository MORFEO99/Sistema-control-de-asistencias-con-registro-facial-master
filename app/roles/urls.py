from django.urls import path
from . import views

app_name = "roles"

urlpatterns = [
    path("acceso-denegado/", views.acceso_denegado, name="acceso_denegado"),
]

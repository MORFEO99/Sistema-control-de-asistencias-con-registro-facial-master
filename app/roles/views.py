from django.shortcuts import render


def acceso_denegado(request):
    """Página que indica al usuario que no tiene permiso para acceder a la vista solicitada."""
    return render(request, "roles/acceso_denegado.html")

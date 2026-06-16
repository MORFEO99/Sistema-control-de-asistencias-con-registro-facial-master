from django.shortcuts import render, redirect
from app.roles.decorators import login_requerido, solo_docente
from app.academico.models import AsignacionDocente, Semestre
from .models import Docente

def get_docente_actual(request):
    cod_usuario = request.session.get('usuario')
    if not cod_usuario:
        return None
    try:
        return Docente.objects.select_related("usuario").get(usuario__codUsuario=cod_usuario)
    except Docente.DoesNotExist:
        return None
    
    
@login_requerido
@solo_docente
def perfil(request):
    docente = get_docente_actual(request)
    if not docente:
        return redirect('index')

    semestres = Semestre.objects.filter(
        paralelo__asignaciondocente__docente=docente
    ).distinct()

    return render(request, "docente/perfil.html", {
        "docente": docente,
        "semestres": semestres
    })




@login_requerido
@solo_docente
def asignacionMaterias(request):
    docente = get_docente_actual(request)
    if not docente:
        return redirect('index')
    asignaciones = AsignacionDocente.objects.filter(docente=docente).select_related(
        "paralelo", "materia", "paralelo__semestre", "paralelo__aula", "horario"
    )
    return render(request, "docente/asignacion.html", {"docente": docente, "asignaciones": asignaciones})

@login_requerido
@solo_docente
def tomar_asistencia_docente(request, asignacion_id):
    """Forward the docente attendance request to the central asistencia view.
    This keeps the attendance logic in a single place.
    """
    # Import inside function to avoid circular import issues
    from app.asistencia.views import tomar_asistencia
    return tomar_asistencia(request, asignacion_id=asignacion_id)

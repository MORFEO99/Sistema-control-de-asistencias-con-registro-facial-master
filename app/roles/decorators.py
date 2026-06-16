from django.shortcuts import redirect
from django.http import HttpResponseForbidden
from functools import wraps
from .models import PerfilUsuario, registrar_auditoria


def get_perfil(request):
    """Obtiene el PerfilUsuario del usuario en sesión. Retorna None si no está autenticado."""
    cod_usuario = request.session.get('usuario')
    if not cod_usuario:
        return None
    try:
        return PerfilUsuario.objects.select_related('rol', 'usuario').get(
            usuario__codUsuario=cod_usuario,
            activo=True
        )
    except PerfilUsuario.DoesNotExist:
        return None


def login_requerido(view_func):
    """Decorador que exige que el usuario tenga sesión activa."""
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.session.get('usuario'):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapped


def requiere_rol(*roles_permitidos):
    """
    Decorador que restringe el acceso a una vista a ciertos roles.
    
    Uso:
        @requiere_rol('DOCENTE', 'SUPER_ADMIN')
        def mi_vista(request): ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            perfil = get_perfil(request)

            if not perfil:
                return redirect('login')

            if perfil.bloqueado:
                return redirect('cuenta_bloqueada')

            if perfil.rol.nombre not in roles_permitidos:
                # Registrar intento de acceso denegado
                from app.usuarios.models import Usuario
                try:
                    usuario_obj = Usuario.objects.get(codUsuario=request.session.get('usuario'))
                except Usuario.DoesNotExist:
                    usuario_obj = None

                registrar_auditoria(
                    usuario=usuario_obj,
                    accion='ACCESO_DENEGADO',
                    modulo=view_func.__name__,
                    descripcion=f"Rol '{perfil.rol.nombre}' intentó acceder a vista restringida a {roles_permitidos}",
                    ip=request.META.get('REMOTE_ADDR'),
                    exitoso=False,
                )
                return redirect('roles:acceso_denegado')

            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator


# Alias convenientes por grupos de roles
def solo_admin(view_func):
    return requiere_rol('SUPER_ADMIN')(view_func)


def solo_docente(view_func):
    return requiere_rol('DOCENTE', 'SUPER_ADMIN')(view_func)


def solo_estudiante(view_func):
    return requiere_rol('ESTUDIANTE', 'SUPER_ADMIN')(view_func)


def personal_academico(view_func):
    """Director, Secretario, Coordinador, Jefe, Decano, SuperAdmin."""
    return requiere_rol(
        'SUPER_ADMIN', 'DECANO', 'JEFE_CARRERA',
        'COORDINADOR', 'DIRECTOR_CARRERA', 'SECRETARIO'
    )(view_func)


def puede_ver_reportes(view_func):
    """Cualquier rol con acceso a reportes."""
    return requiere_rol(
        'SUPER_ADMIN', 'DECANO', 'JEFE_CARRERA', 'COORDINADOR',
        'DIRECTOR_CARRERA', 'SECRETARIO', 'DOCENTE', 'BIOMETRICO',
        'RRHH', 'SOPORTE', 'SEGURIDAD', 'ESTUDIANTE', 'VISITANTE'
    )(view_func)

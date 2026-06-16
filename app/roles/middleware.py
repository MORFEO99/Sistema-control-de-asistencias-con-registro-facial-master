from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin
from .models import PerfilUsuario


class SeguridadSesionMiddleware(MiddlewareMixin):
    """
    Middleware que:
    1. Actualiza el campo 'ultimo_acceso' e IP en cada request autenticado.
    2. Bloquea el acceso si el usuario está marcado como bloqueado.
    3. Inyecta 'perfil_usuario' en el request para uso en vistas y templates.
    """

    # Rutas que no requieren sesión activa (públicas)
    RUTAS_PUBLICAS = {
        '/',
        '/usuarios/login/',
        '/usuarios/cambiar-password/',
        '/acceso-denegado/',
        '/cuenta-bloqueada/',
    }

    def process_request(self, request):
        cod_usuario = request.session.get('usuario')
        request.perfil_usuario = None  # default

        if not cod_usuario:
            return None

        try:
            perfil = PerfilUsuario.objects.select_related('rol', 'usuario').get(
                usuario__codUsuario=cod_usuario,
                activo=True,
            )
            request.perfil_usuario = perfil

            # Si el usuario está bloqueado, limpiar sesión y redirigir
            if perfil.bloqueado:
                from django.shortcuts import redirect
                del request.session['usuario']
                return redirect('cuenta_bloqueada')

            # Actualizar último acceso cada 5 minutos para no saturar la DB
            ahora = timezone.now()
            if (perfil.ultimo_acceso is None or
                    (ahora - perfil.ultimo_acceso).seconds > 300):
                perfil.ultimo_acceso = ahora
                perfil.ip_ultimo_acceso = request.META.get('REMOTE_ADDR')
                perfil.save(update_fields=['ultimo_acceso', 'ip_ultimo_acceso'])

        except PerfilUsuario.DoesNotExist:
            # El usuario tiene sesión pero no tiene PerfilUsuario aún (ej. pre-migración)
            request.perfil_usuario = None

        return None

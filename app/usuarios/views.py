from django.shortcuts import render, redirect
from .models import Usuario
from app.estudiante.models import Estudiante
from app.docente.models import Docente
from app.direccionCarrera.models import DireccionCarrera
from .forms import LoginForm
import logging
logger = logging.getLogger('auditoria')

def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        codigo = form.cleaned_data['codigo']
        password = form.cleaned_data['password']
        try:
            user = Usuario.objects.get(codUsuario=codigo)
            if user.check_password(password):
                ip = request.META.get('REMOTE_ADDR')
                logger.info(f"Inicio de sesión exitoso: {user.codUsuario} desde IP {ip}")
                # Guardar sesión
                request.session['usuario'] = user.codUsuario

                # Crear o obtener PerfilUsuario y registrar acceso
                from app.roles.models import PerfilUsuario, registrar_auditoria
                perfil, created = PerfilUsuario.objects.get_or_create(
                    usuario=user,
                    defaults={'rol': None}  # rol se asignará posteriormente
                )
                perfil.registrar_acceso(ip=ip)
                # Registrar auditoría de login
                registrar_auditoria(
                    usuario=user,
                    accion='LOGIN',
                    modulo='login_view',
                    descripcion='Login exitoso',
                    ip=ip,
                    exitoso=True,
                )

                # Obtener perfil actualizado con rol
                perfil = PerfilUsuario.objects.select_related('rol').get(usuario=user)
                role_name = perfil.rol.nombre if perfil.rol else None
                # Mapeo de roles a nombres de URL de Django (nombre de la ruta)
                role_redirects = {
                    'SUPER_ADMIN': 'admin:index',
                    'DECANO': 'direccionCarrera:perfil',
                    'JEFE_CARRERA': 'direccionCarrera:perfil',
                    'COORDINADOR': 'direccionCarrera:perfil',
                    'DIRECTOR_CARRERA': 'direccionCarrera:perfil',
                    'SECRETARIO': 'direccionCarrera:perfil',
                    'DOCENTE': 'docente:perfil',
                    'BIOMETRICO': 'biometrico_index',
                    'RRHH': 'dashboard:super_admin',
                    'SOPORTE': 'dashboard:super_admin',
                    'SEGURIDAD': 'dashboard:super_admin',
                    'ESTUDIANTE': 'estudiante:perfil',
                    'VISITANTE': 'index',
                }
                from django.urls import reverse, NoReverseMatch
                url_name = role_redirects.get(role_name, 'index')
                try:
                    return redirect(reverse(url_name))
                except NoReverseMatch:
                    return redirect('index')

            else:
                return render(request, "usuarios/login.html", {
                    "form": form,
                    "error": "Contraseña incorrecta"
                })

        except Usuario.DoesNotExist:
            return render(request, "usuarios/login.html", { "form": form, "error": "El usuario no existe"})
    return render(request, "usuarios/login.html", {"form": form})
def cambiar_password(request):
    cod_usuario = request.session.get('usuario')
    if not cod_usuario:
        return redirect('login')
    
    from .models import Usuario  # si ya está importado arriba, omite esta línea
    usuario = Usuario.objects.get(codUsuario=cod_usuario)
    error = None
    exito = None
    
    if request.method == 'POST':
        nueva = request.POST.get('nueva_password')
        confirmar = request.POST.get('confirmar_password')
        
        if nueva and nueva == confirmar:
            usuario.password = nueva   # el modelo lo hashea automáticamente
            usuario.save()
            logger.info(f"Usuario {usuario.codUsuario} cambió su contraseña")
            exito = "Contraseña cambiada exitosamente"
        else:
            error = "Las contraseñas no coinciden"
    
    return render(request, 'usuarios/cambiar_password.html', {
        'error': error,
        'exito': exito,
    })
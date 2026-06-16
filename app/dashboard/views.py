from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.views.generic import TemplateView

# Import models for dashboard statistics
from app.aula.models import Aula
from app.asistencia.models import Asistencia
from app.notificaciones.models import Notificacion
from app.roles.models import PerfilUsuario

from app.roles.decorators import requiere_rol

# Super Admin Dashboard
@method_decorator([login_required, requiere_rol('SUPER_ADMIN')], name='dispatch')
class SuperAdminDashboard(TemplateView):
    template_name = 'dashboard/super_admin.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_aulas'] = Aula.objects.count()
        context['total_asistencias'] = Asistencia.objects.count()
        context['total_notificaciones'] = Notificacion.objects.count()
        context['total_bloqueados'] = PerfilUsuario.objects.filter(bloqueado=True).count()
        return context

# Decano Dashboard
@method_decorator([login_required, requiere_rol('DECANO')], name='dispatch')
class DecanoDashboard(TemplateView):
    template_name = 'dashboard/decano.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_aulas'] = Aula.objects.count()
        context['total_asistencias'] = Asistencia.objects.count()
        context['total_notificaciones'] = Notificacion.objects.count()
        context['total_bloqueados'] = PerfilUsuario.objects.filter(bloqueado=True).count()
        return context

# Secretaria Dashboard
@method_decorator([login_required, requiere_rol('SECRETARIA')], name='dispatch')
class SecretariaDashboard(TemplateView):
    template_name = 'dashboard/secretaria.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_aulas'] = Aula.objects.count()
        context['total_asistencias'] = Asistencia.objects.count()
        context['total_notificaciones'] = Notificacion.objects.count()
        context['total_bloqueados'] = PerfilUsuario.objects.filter(bloqueado=True).count()
        return context

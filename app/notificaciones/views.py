from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from app.roles.decorators import requiere_rol
from .models import Notificacion

@method_decorator(requiere_rol('SUPER_ADMIN'), name='dispatch')
class NotificacionListView(LoginRequiredMixin, ListView):
    model = Notificacion
    template_name = 'notificaciones/list.html'
    context_object_name = 'notificaciones'
    paginate_by = 20

    def get_queryset(self):
        return Notificacion.objects.filter(destinatario=self.request.user).order_by('-creado_en')

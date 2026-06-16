from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from .models import Aula
from app.roles.decorators import requiere_rol

@method_decorator([login_required, requiere_rol('SUPER_ADMIN')], name='dispatch')
class AulaListView(ListView):
    model = Aula
    template_name = 'aula/list.html'
    context_object_name = 'aulas'

@method_decorator([login_required, requiere_rol('SUPER_ADMIN')], name='dispatch')
class AulaCreateView(CreateView):
    model = Aula
    fields = ['nombre', 'capacidad', 'equipamiento', 'tiene_camara']
    template_name = 'aula/form.html'
    success_url = reverse_lazy('aula:list')

@method_decorator([login_required, requiere_rol('SUPER_ADMIN')], name='dispatch')
class AulaUpdateView(UpdateView):
    model = Aula
    fields = ['nombre', 'capacidad', 'equipamiento', 'tiene_camara']
    template_name = 'aula/form.html'
    success_url = reverse_lazy('aula:list')

@method_decorator([login_required, requiere_rol('SUPER_ADMIN')], name='dispatch')
class AulaDeleteView(DeleteView):
    model = Aula
    template_name = 'aula/confirm_delete.html'
    success_url = reverse_lazy('aula:list')

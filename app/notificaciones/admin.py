from django.contrib import admin
from .models import Notificacion

@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'destinatario', 'leido', 'creado_en')
    list_filter = ('leido', 'creado_en')
    search_fields = ('titulo', 'mensaje', 'destinatario__username')
    ordering = ('-creado_en',)

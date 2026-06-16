from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from app.asistencia.models import Asistencia
from .models import Notificacion

User = get_user_model()

@receiver(post_save, sender=Asistencia)
def crear_notificacion_asistencia(sender, instance, created, **kwargs):
    """Crea una notificación para el estudiante cuando se registra su asistencia.
    Si la asistencia contiene alguna condición de error (ej. retraso), se puede personalizar.
    """
    if created:
        titulo = "Asistencia registrada"
        mensaje = f"Se ha registrado su asistencia el {instance.fecha_ingreso} a las {instance.hora_ingreso}."
        Notificacion.objects.create(
            destinatario=instance.estudiante.usuario,  # assuming Estudiante has OneToOne to Usuario
            titulo=titulo,
            mensaje=mensaje,
        )

@receiver(post_save, sender=User)
def crear_notificacion_usuario(sender, instance, created, **kwargs):
    """Crea una notificación de bienvenida al crear un nuevo usuario (estudiante o docente)."""
    if created:
        titulo = "Cuenta creada"
        mensaje = f"Bienvenido/a, {instance.codUsuario}. Su cuenta ha sido creada exitosamente."
        Notificacion.objects.create(
            destinatario=instance,
            titulo=titulo,
            mensaje=mensaje,
        )

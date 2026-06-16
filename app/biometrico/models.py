from django.db import models
from django.utils import timezone

class HistorialBiometrico(models.Model):
    """Registro histórico de imágenes faciales de usuarios para auditoría y re-entrenamiento."""
    usuario = models.ForeignKey('usuarios.Usuario', on_delete=models.CASCADE, related_name='historial_biometrico')
    imagen = models.ImageField(upload_to='biometria/')
    fecha_registro = models.DateTimeField(default=timezone.now)
    descripcion = models.TextField(blank=True, default='')

    def __str__(self):
        return f"{self.usuario.codUsuario} - {self.fecha_registro.strftime('%Y-%m-%d %H:%M')}"

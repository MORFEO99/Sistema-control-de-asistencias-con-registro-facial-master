from django.db import models

class Aula(models.Model):
    """Representa un aula con capacidad, equipamiento y cámara opcional."""
    nombre = models.CharField(max_length=100, unique=True)
    capacidad = models.PositiveIntegerField(help_text="Número máximo de personas que el aula puede albergar")
    equipamiento = models.TextField(blank=True, help_text="Descripción del equipamiento (p.ej. proyectores, pizarra)" )
    tiene_camara = models.BooleanField(default=False, help_text="Indica si el aula posee cámara para reconocimiento facial")

    def __str__(self):
        return f"{self.nombre} (Cap: {self.capacidad})"

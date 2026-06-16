from django.db import models
from django.utils import timezone


class Rol(models.Model):
    """Modelo central de roles del sistema universitario."""
    ROLES = [
        ('SUPER_ADMIN',      'Super Administrador'),
        ('DECANO',           'Decano'),
        ('JEFE_CARRERA',     'Jefe de Carrera'),
        ('COORDINADOR',      'Coordinador de Carrera'),
        ('DIRECTOR_CARRERA', 'Director de Carrera'),
        ('SECRETARIO',       'Secretario Académico'),
        ('DOCENTE',          'Docente'),
        ('BIOMETRICO',       'Encargado Biométrico'),
        ('RRHH',             'Recursos Humanos'),
        ('SOPORTE',          'Soporte Técnico'),
        ('SEGURIDAD',        'Seguridad Universitaria'),
        ('ESTUDIANTE',       'Estudiante'),
        ('VISITANTE',        'Visitante'),
    ]

    nombre = models.CharField(max_length=50, choices=ROLES, unique=True)
    descripcion = models.TextField(blank=True, default='')
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
        ordering = ['nombre']

    def __str__(self):
        return self.get_nombre_display()


class PerfilUsuario(models.Model):
    """
    Tabla puente que conecta el Usuario del sistema con su Rol.
    Evita modificar el modelo Usuario existente y sus migraciones.
    """
    usuario = models.OneToOneField(
        'usuarios.Usuario',
        on_delete=models.CASCADE,
        related_name='perfil'
    )
    rol = models.ForeignKey(
        Rol,
        on_delete=models.PROTECT,
        related_name='perfiles'
    )
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    ultimo_acceso = models.DateTimeField(null=True, blank=True)
    ip_ultimo_acceso = models.GenericIPAddressField(null=True, blank=True)
    intentos_fallidos = models.IntegerField(default=0)
    bloqueado = models.BooleanField(default=False)
    fecha_bloqueo = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuarios'

    def __str__(self):
        return f"{self.usuario.codUsuario} - {self.rol}"

    def registrar_acceso(self, ip=None):
        """Actualiza el timestamp y la IP del último acceso exitoso."""
        self.ultimo_acceso = timezone.now()
        self.ip_ultimo_acceso = ip
        self.intentos_fallidos = 0  # reset al acceder exitosamente
        self.save(update_fields=['ultimo_acceso', 'ip_ultimo_acceso', 'intentos_fallidos'])

    def incrementar_intentos(self):
        """Incrementa los intentos fallidos y bloquea si supera el límite."""
        self.intentos_fallidos += 1
        if self.intentos_fallidos >= 5:
            self.bloqueado = True
            self.fecha_bloqueo = timezone.now()
        self.save(update_fields=['intentos_fallidos', 'bloqueado', 'fecha_bloqueo'])

    def desbloquear(self):
        """Desbloquea el usuario y resetea los intentos."""
        self.bloqueado = False
        self.intentos_fallidos = 0
        self.fecha_bloqueo = None
        self.save(update_fields=['bloqueado', 'intentos_fallidos', 'fecha_bloqueo'])

    @property
    def es_super_admin(self):
        return self.rol.nombre == 'SUPER_ADMIN'

    @property
    def es_docente(self):
        return self.rol.nombre == 'DOCENTE'

    @property
    def es_estudiante(self):
        return self.rol.nombre == 'ESTUDIANTE'


class AuditoriaLog(models.Model):
    """Registro completo de auditoría de acciones en el sistema."""
    ACCIONES = [
        ('LOGIN',    'Inicio de Sesión'),
        ('LOGOUT',   'Cierre de Sesión'),
        ('CREAR',    'Creación de Registro'),
        ('EDITAR',   'Edición de Registro'),
        ('ELIMINAR', 'Eliminación de Registro'),
        ('VER',      'Consulta de Datos'),
        ('EXPORTAR', 'Exportación de Reporte'),
        ('BLOQUEO',  'Bloqueo de Usuario'),
        ('ACCESO_DENEGADO', 'Acceso Denegado'),
    ]

    usuario = models.ForeignKey(
        'usuarios.Usuario',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='auditoria_logs'
    )
    accion = models.CharField(max_length=20, choices=ACCIONES)
    modulo = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, default='')
    ip = models.GenericIPAddressField(null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    detalle = models.JSONField(null=True, blank=True)
    exitoso = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Log de Auditoría'
        verbose_name_plural = 'Logs de Auditoría'
        ordering = ['-fecha']

    def __str__(self):
        usuario_str = self.usuario.codUsuario if self.usuario else 'Anónimo'
        return f"[{self.fecha.strftime('%d/%m/%Y %H:%M')}] {usuario_str} - {self.accion} en {self.modulo}"


def registrar_auditoria(usuario=None, accion='VER', modulo='', descripcion='', ip=None, detalle=None, exitoso=True):
    """Función helper para registrar acciones en el log de auditoría."""
    AuditoriaLog.objects.create(
        usuario=usuario,
        accion=accion,
        modulo=modulo,
        descripcion=descripcion,
        ip=ip,
        detalle=detalle,
        exitoso=exitoso,
    )

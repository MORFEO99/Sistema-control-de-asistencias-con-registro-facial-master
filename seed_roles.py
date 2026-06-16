import os
import django
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'system_control_asistencia.settings')
django.setup()

from app.roles.models import Rol, PerfilUsuario
from app.usuarios.models import Usuario

# Definir los roles (ya están en Rol.ROLES)

def crear_roles():
    created = []
    for codigo, nombre in Rol.ROLES:
        rol, created_obj = Rol.objects.get_or_create(nombre=codigo, defaults={'descripcion': nombre})
        if created_obj:
            created.append(codigo)
    print(f"Roles creados: {created}")

def crear_superadmin():
    # Crear usuario admin si no existe
    admin_user, _ = Usuario.objects.get_or_create(codUsuario='admin', defaults={
        'nombre': 'Super',
        'apellido': 'Admin',
        'password': 'admin123',
    })
    # Save to trigger hashing in model's save()
    admin_user.save()
    # Assign role SUPER_ADMIN
    super_role = Rol.objects.get(nombre='SUPER_ADMIN')
    perfil, _ = PerfilUsuario.objects.get_or_create(usuario=admin_user, defaults={'rol': super_role})

if __name__ == '__main__':
    crear_roles()
    crear_superadmin()

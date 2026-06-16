import os
import django

# Configurar el entorno de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'system_control_asistencia.settings')
django.setup()

from app.usuarios.models import Usuario

# Lista de usuarios a crear
usuarios_a_crear = [
    {'codUsuario': 'admin', 'password': '123'},
    {'codUsuario': 'docente', 'password': '123'},
    {'codUsuario': '12345', 'password': '1234567'},
]

for datos in usuarios_a_crear:
    # get_or_create para evitar errores si ya existen
    usuario, created = Usuario.objects.get_or_create(codUsuario=datos['codUsuario'])
    # Se asigna la contraseña plana, el método save() del modelo se encarga de hashearla
    usuario.password = datos['password']
    usuario.save()
    
    if created:
        print(f"Creado usuario: {datos['codUsuario']} con contraseña: {datos['password']}")
    else:
        print(f"Actualizada contraseña para el usuario: {datos['codUsuario']}")

print("Proceso completado.")

import os
import django
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'system_control_asistencia.settings')
django.setup()

from app.usuarios.models import Usuario
from app.academico.models import Carrera, Semestre, Aula, Paralelo
from app.direccionCarrera.models import DireccionCarrera
from app.docente.models import Docente
from app.estudiante.models import Estudiante

# Crear registros básicos que se necesitan por las llaves foráneas
carrera, _ = Carrera.objects.get_or_create(codCarrera="SIS", defaults={'nombre': 'Ingenieria de Sistemas'})
semestre, _ = Semestre.objects.get_or_create(nombre="Primer Semestre")
aula, _ = Aula.objects.get_or_create()
paralelo, _ = Paralelo.objects.get_or_create(numeroParalelo="A", aula=aula, carrera=carrera, semestre=semestre)

# 1. Admin -> DireccionCarrera
try:
    usuario_admin = Usuario.objects.get(codUsuario='admin')
    DireccionCarrera.objects.get_or_create(
        usuario=usuario_admin,
        defaults={
            'codDireccionCarrera': 1,
            'nombre': 'Admin',
            'apellido': 'Sistema',
            'carrera': carrera,
            'fecha_nacimiento': date(1980, 1, 1),
            'correo_intitucional': 'admin@sistema.com',
            'telefono': 12345678
        }
    )
    print("Rol DireccionCarrera asignado a admin")
except Exception as e:
    print(f"Error con admin: {e}")

# 2. Docente -> Docente
try:
    usuario_docente = Usuario.objects.get(codUsuario='docente')
    Docente.objects.get_or_create(
        usuario=usuario_docente,
        defaults={
            'codDocente': 1,
            'nombre': 'Juan',
            'apellido': 'Docente',
            'telefono': 87654321,
            'correo_institucional': 'docente@sistema.com',
            'fecha_nacimiento': date(1985, 5, 5),
            'carrera': carrera
        }
    )
    print("Rol Docente asignado a docente")
except Exception as e:
    print(f"Error con docente: {e}")

# 3. Estudiante -> Estudiante
try:
    usuario_estudiante = Usuario.objects.get(codUsuario='12345')
    Estudiante.objects.get_or_create(
        usuario=usuario_estudiante,
        defaults={
            'RU': 12345,
            'nombre': 'Pedro',
            'apellido': 'Estudiante',
            'fecha_nacimiento': date(2000, 10, 10),
            'correo_institucional': 'alumno1@sistema.com',
            'telefono': 11112222,
            'carrera': carrera,
            'paralelo': paralelo,
            'semestre': semestre
        }
    )
    print("Rol Estudiante asignado a 12345")
except Exception as e:
    print(f"Error con 12345: {e}")

print("Proceso de roles completado.")

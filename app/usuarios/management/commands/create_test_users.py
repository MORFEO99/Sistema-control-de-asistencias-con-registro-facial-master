import sys
from datetime import date
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from app.usuarios.models import Usuario
from app.roles.models import Rol, PerfilUsuario
from app.academico.models import Carrera, Semestre, Aula, Paralelo, Materia, Horario, AsignacionDocente
from app.direccionCarrera.models import DireccionCarrera
from app.docente.models import Docente
from app.estudiante.models import Estudiante

class Command(BaseCommand):
    help = 'Create test users for each system role with temporary passwords.'

    def handle(self, *args, **options):
        # 1. Asegurar la existencia de registros académicos base
        carrera, _ = Carrera.objects.get_or_create(codCarrera="SIS", defaults={'nombre': 'Ingenieria de Sistemas'})
        semestre, _ = Semestre.objects.get_or_create(nombre="Primer Semestre")
        aula, _ = Aula.objects.get_or_create()
        paralelo, _ = Paralelo.objects.get_or_create(numeroParalelo="A", aula=aula, carrera=carrera, semestre=semestre)

        # Crear Materias de prueba
        materia_prog, _ = Materia.objects.get_or_create(materiaID="SIS-101", defaults={'nombre': 'Programación I', 'semestre': semestre})
        materia_db, _ = Materia.objects.get_or_create(materiaID="SIS-202", defaults={'nombre': 'Base de Datos I', 'semestre': semestre})

        # Crear Horarios de prueba
        from datetime import time as dtime
        horario_lu, _ = Horario.objects.get_or_create(dia="LU", hora_inicio=dtime(8, 0), hora_fin=dtime(9, 30))
        horario_ma, _ = Horario.objects.get_or_create(dia="MA", hora_inicio=dtime(9, 45), hora_fin=dtime(11, 15))

        # 2. Definir los roles (por si acaso no están creados)
        for rol_cod, rol_desc in Rol.ROLES:
            Rol.objects.get_or_create(nombre=rol_cod, defaults={'descripcion': rol_desc})

        # 3. Definir usuarios de prueba con credenciales cortas
        # Estructura: (codUsuario, password, role_name, nombre, apellido)
        users = [
            ('admin', '123', 'SUPER_ADMIN', 'Super', 'Admin'),
            ('decano', '123', 'DECANO', 'Juan', 'Decano'),
            ('jefe_carrera', '123', 'JEFE_CARRERA', 'Carlos', 'Jefe'),
            ('coordinador', '123', 'COORDINADOR', 'Ana', 'Coordinador'),
            ('director_carrera', '123', 'DIRECTOR_CARRERA', 'Luis', 'Director'),
            ('secretario', '123', 'SECRETARIO', 'Maria', 'Secretaria'),
            ('docente', '123', 'DOCENTE', 'Pedro', 'Docente'),
            ('biometrico', '123', 'BIOMETRICO', 'Bio', 'User'),
            ('rrhh', '123', 'RRHH', 'Recursos', 'Humanos'),
            ('soporte', '123', 'SOPORTE', 'Soporte', 'Tecnico'),
            ('seguridad', '123', 'SEGURIDAD', 'Seguridad', 'Guardia'),
            ('12345', '1234567', 'ESTUDIANTE', 'Pedro', 'Estudiante'),
            ('101', '202', 'ESTUDIANTE', 'Juan', 'Alumno'),
            ('visitante', '123', 'VISITANTE', 'Visita', 'Anonima'),
        ]

        # Limpiar usuarios obsoletos para evitar conflictos de integridad y datos de prueba viejos
        new_cods = [u[0] for u in users]
        deleted_count, _ = Usuario.objects.exclude(codUsuario__in=new_cods).delete()
        if deleted_count:
            self.stdout.write(self.style.WARNING(f'Deleted {deleted_count} obsolete users.'))

        dir_carrera_idx = 1
        docente_idx = 1

        for cod, raw_pass, role_key, nombre, apellido in users:
            # Crear o actualizar el Usuario
            usuario, created_user = Usuario.objects.get_or_create(codUsuario=cod)
            usuario.password = make_password(raw_pass)
            usuario.save()
            
            if created_user:
                self.stdout.write(self.style.SUCCESS(f'Created user {cod}'))
            else:
                self.stdout.write(self.style.WARNING(f'Updated password for user {cod}'))

            # Obtener el Rol
            try:
                rol = Rol.objects.get(nombre=role_key)
            except Rol.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Role {role_key} does not exist. Skipping.'))
                continue

            # Crear o actualizar el PerfilUsuario (puente de Rol)
            perfil, created_perf = PerfilUsuario.objects.get_or_create(usuario=usuario, defaults={'rol': rol})
            if not created_perf:
                perfil.rol = rol
                perfil.save()

            # Crear registros de perfil específicos según el rol
            if role_key == 'ESTUDIANTE':
                # El codUsuario debe ser convertible a entero para el RU
                try:
                    ru_val = int(cod)
                    Estudiante.objects.get_or_create(
                        usuario=usuario,
                        defaults={
                            'RU': ru_val,
                            'nombre': nombre,
                            'apellido': apellido,
                            'fecha_nacimiento': date(2000, 1, 1),
                            'correo_institucional': f'estudiante_{ru_val}@sistema.com',
                            'telefono': 70000000 + ru_val % 100000,
                            'carrera': carrera,
                            'paralelo': paralelo,
                            'semestre': semestre
                        }
                    )
                except ValueError:
                    self.stdout.write(self.style.ERROR(f'Username {cod} is not a valid RU (integer). Cannot create student profile.'))

            elif role_key == 'DOCENTE':
                doc, _ = Docente.objects.get_or_create(
                    usuario=usuario,
                    defaults={
                        'codDocente': docente_idx,
                        'nombre': nombre,
                        'apellido': apellido,
                        'telefono': 71000000 + docente_idx,
                        'correo_institucional': f'{cod}@sistema.com',
                        'fecha_nacimiento': date(1980, 1, 1),
                        'carrera': carrera
                    }
                )
                docente_idx += 1

                # Asignar materias y horarios al docente
                AsignacionDocente.objects.get_or_create(
                    docente=doc,
                    materia=materia_prog,
                    paralelo=paralelo,
                    horario=horario_lu
                )
                AsignacionDocente.objects.get_or_create(
                    docente=doc,
                    materia=materia_db,
                    paralelo=paralelo,
                    horario=horario_ma
                )

            elif role_key in ['SUPER_ADMIN', 'DECANO', 'JEFE_CARRERA', 'COORDINADOR', 'DIRECTOR_CARRERA', 'SECRETARIO']:
                DireccionCarrera.objects.get_or_create(
                    usuario=usuario,
                    defaults={
                        'codDireccionCarrera': dir_carrera_idx,
                        'nombre': nombre,
                        'apellido': apellido,
                        'carrera': carrera,
                        'fecha_nacimiento': date(1980, 1, 1),
                        'correo_intitucional': f'{cod}@sistema.com',
                        'telefono': 72000000 + dir_carrera_idx
                    }
                )
                dir_carrera_idx += 1

        self.stdout.write(self.style.SUCCESS('All test users and roles processed successfully.'))

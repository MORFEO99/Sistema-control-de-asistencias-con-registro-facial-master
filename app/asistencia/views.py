import base64
import numpy as np
import cv2
from django.shortcuts import render
from app.reconocimientoFacial.face_services import procesar_frame
from app.asistencia.services import registrar_asistencia
from django.utils import timezone
from app.reconocimientoFacial.arduino import abrir_puerta
from django.http import JsonResponse


def tomar_asistencia(request, asignacion_id=None):
    """Handle attendance capture.
    - GET  : render the camera page.
    - POST : receive base64 image, process facial recognition, register attendance.
    Returns JSON responses for POST and simple error handling.
    """
    if request.method == "GET":
        # Show the capture page; asignacion_id is passed for context
        # Obtener docente actual para que el navbar tenga la información necesaria
        from app.docente.views import get_docente_actual
        from app.academico.models import AsignacionDocente
        from app.estudiante.models import Estudiante

        docente = get_docente_actual(request)
        estudiantes_lista = []
        asignacion = None
        if asignacion_id:
            try:
                asignacion = AsignacionDocente.objects.get(id=asignacion_id)
                estudiantes_lista = Estudiante.objects.filter(paralelo=asignacion.paralelo)
            except AsignacionDocente.DoesNotExist:
                pass

        return render(request, "asistencia/tomar_asistencia.html", {
            "asignacion_id": asignacion_id, 
            "docente": docente,
            "asignacion": asignacion,
            "estudiantes_lista": estudiantes_lista
        })

    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido, use POST"}, status=405)

    # Ensure asignación id is provided
    if asignacion_id is None:
        return JsonResponse({"error": "Asignación no especificada"}, status=400)

    data_url = request.POST.get("imagen")
    if not data_url:
        return JsonResponse({"error": "No se recibió imagen"}, status=400)

    # Convert base64 to OpenCV image
    try:
        _, imgstr = data_url.split(';base64,')
        img_bytes = base64.b64decode(imgstr)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    except Exception as e:
        return JsonResponse({"error": f"Error al decodificar imagen: {e}"}, status=400)

    # Process frame with facial recognition
    frame_procesado, estudiantes = procesar_frame(frame)

    # Encode processed image back to base64 for optional front‑end display
    _, buffer = cv2.imencode('.jpg', frame_procesado)
    img_base64 = base64.b64encode(buffer).decode('utf-8')

    ahora = timezone.localtime(timezone.now())
    hora_registro = ahora.strftime("%H:%M")
    fecha_registro = ahora.strftime("%d/%m/%Y")

    if not estudiantes:
        return JsonResponse({
            "mensaje": "Estudiante no encontrado",
            "imagen": img_base64,
            "hora_registro": hora_registro,
            "fecha_registro": fecha_registro
        }, status=200)

    # Register attendance
    mensajes = []
    exitos = 0
    estudiantes_data = []

    for estudiante in estudiantes:
        asistencia, mensaje = registrar_asistencia(estudiante)
        mensajes.append(f"{estudiante.nombre}: {mensaje}")
        if asistencia:
            exitos += 1
        estudiantes_data.append({
            "id": estudiante.id,
            "nombre": str(estudiante)
        })

    if exitos > 0:
        abrir_puerta()

    return JsonResponse({
        "mensaje": " | ".join(mensajes),
        "estudiantes": estudiantes_data,
        "asistencia": exitos > 0,
        "imagen": img_base64,
        "hora_registro": hora_registro,
        "fecha_registro": fecha_registro
    }, status=200)

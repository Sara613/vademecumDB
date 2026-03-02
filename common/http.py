# ─────────────────────────────────────────────────────────────
# common/http.py — Respuestas HTTP estandarizadas
#
# ¿Por qué existe este archivo?
# Sin esto, cada ruta devolvería respuestas diferentes:
#   una devuelve {"result": ...}, otra {"data": ...}, otra solo el objeto...
# Eso es caótico. Este archivo crea funciones reutilizables para que
# TODAS las respuestas del servidor tengan siempre el mismo formato:
#
#   {
#       "status":  "success" o "error",
#       "message": "texto descriptivo",
#       "data":    el objeto o null
#   }
#
# ¿Qué son los códigos HTTP?
#   200 → Todo bien, aquí tienes lo que pediste
#   201 → Creé algo nuevo exitosamente
#   400 → Hiciste algo mal en tu solicitud (falta un campo, etc.)
#   404 → No encontré lo que buscas
#   500 → Yo el servidor tuve un error inesperado

from flask import jsonify
# jsonify convierte un diccionario Python a una respuesta JSON de Flask


def ok(data=None, message="OK"):
    """
    200 — La solicitud fue exitosa.
    Se usa en: GET (consultas), PUT (actualizaciones), DELETE (borrados).
    """
    return jsonify({
        "status":  "success",
        "message": message,
        "data":    data
    }), 200


def created(data=None, message="Recurso creado exitosamente"):
    """
    201 — Se creó un nuevo recurso.
    Se usa en: POST (inserciones).
    """
    return jsonify({
        "status":  "success",
        "message": message,
        "data":    data
    }), 201


def bad_request(message="Solicitud incorrecta", errors=None):
    """
    400 — Error del cliente: faltó un campo, el formato es incorrecto, etc.
    Se usa cuando el usuario envía datos incompletos o inválidos.
    """
    return jsonify({
        "status":  "error",
        "message": message,
        "errors":  errors   # Lista opcional de qué campos fallaron
    }), 400


def not_found(message="Recurso no encontrado"):
    """
    404 — El recurso que buscas no existe en la base de datos.
    Se usa cuando buscas por ID y ese ID no existe.
    """
    return jsonify({
        "status":  "error",
        "message": message
    }), 404


def internal_server_error(message="Error interno del servidor"):
    """
    500 — El servidor tuvo un error que no esperaba.
    Se usa en el bloque except cuando ocurre una excepción.
    """
    return jsonify({
        "status":  "error",
        "message": message
    }), 500


def forbidden(message="Acceso prohibido"):
    """
    403 — El usuario está autenticado pero no tiene permiso para hacer esto.
    """
    return jsonify({
        "status":  "error",
        "message": message
    }), 403


def unauthorized(message="No autorizado"):
    """
    401 — El usuario no está autenticado (no ha iniciado sesión).
    """
    return jsonify({
        "status":  "error",
        "message": message
    }), 401

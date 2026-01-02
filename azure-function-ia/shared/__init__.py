"""
Módulo compartido para utilidades comunes de Azure Functions.

Este módulo exporta funcionalidades compartidas entre diferentes endpoints,
como configuración, respuestas HTTP y logging.
"""

from .config import obtener_variable_entorno
from .responses import crear_respuesta_error, crear_respuesta_exitosa

__all__ = [
    "obtener_variable_entorno",
    "crear_respuesta_error",
    "crear_respuesta_exitosa",
]

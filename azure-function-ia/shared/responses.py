"""
Módulo de utilidades para respuestas HTTP.

Proporciona funciones helper para crear respuestas HTTP estandarizadas
en Azure Functions.
"""

import azure.functions as func


def crear_respuesta_exitosa(contenido: str, status_code: int = 200) -> func.HttpResponse:
    """
    Crea una respuesta HTTP exitosa.

    Args:
        contenido: Texto de respuesta a enviar al cliente.
        status_code: Código de estado HTTP. Por defecto 200.

    Returns:
        Objeto HttpResponse con el contenido y código especificados.

    Example:
        >>> crear_respuesta_exitosa("Operación exitosa")
        HttpResponse(body="Operación exitosa", status_code=200)
    """
    return func.HttpResponse(contenido, status_code=status_code)


def crear_respuesta_error(
    mensaje: str, status_code: int = 500
) -> func.HttpResponse:
    """
    Crea una respuesta HTTP de error.

    Args:
        mensaje: Mensaje de error descriptivo para el cliente.
        status_code: Código de estado HTTP de error. Por defecto 500.

    Returns:
        Objeto HttpResponse con el mensaje de error y código especificados.

    Example:
        >>> crear_respuesta_error("Recurso no encontrado", 404)
        HttpResponse(body="Error: Recurso no encontrado", status_code=404)
    """
    return func.HttpResponse(f"Error: {mensaje}", status_code=status_code)

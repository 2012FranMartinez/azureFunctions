"""
Módulo de configuración global.

Proporciona acceso centralizado a variables de entorno y configuración
de la aplicación.
"""

import os
from typing import Optional


class Config:
    """Clase de configuración centralizada para la aplicación."""

    # Groq API
    GROQ_API_KEY: str = os.environ.get("GROQ_API_KEY", "")

    # Microsoft Graph API
    GRAPH_CLIENT_ID: str = os.environ.get("GRAPH_CLIENT_ID", "")
    GRAPH_CLIENT_SECRET: str = os.environ.get("GRAPH_CLIENT_SECRET", "")
    GRAPH_TENANT_ID: str = os.environ.get("GRAPH_TENANT_ID", "")
    GRAPH_USER_EMAIL: str = os.environ.get("GRAPH_USER_EMAIL", "")

    # Configuración de emails
    RECIPIENT_EMAIL: str = os.environ.get("RECIPIENT_EMAIL", "")

    # Configuración de entrevistas
    INTERVIEW_CATEGORY: str = os.environ.get("INTERVIEW_CATEGORY", "Entrevista")


def obtener_variable_entorno(clave: str) -> Optional[str]:
    """
    Obtiene el valor de una variable de entorno.

    Args:
        clave: Nombre de la variable de entorno a buscar.

    Returns:
        Valor de la variable de entorno, o None si no existe.

    Example:
        >>> obtener_variable_entorno("GROQ_API_KEY")
        'gsk_...'
    """
    return os.environ.get(clave)

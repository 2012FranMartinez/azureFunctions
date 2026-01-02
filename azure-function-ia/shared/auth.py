"""
Módulo de autenticación y autorización para Azure Functions.

Proporciona funciones para validar la autenticación de Microsoft (Easy Auth)
y verificar que los usuarios autenticados estén en la lista de emails permitidos.
"""

import logging
from typing import Tuple, Optional
from azure.functions import HttpRequest


def obtener_email_usuario(req: HttpRequest) -> Optional[str]:
    """
    Extrae el email del usuario desde los headers de Easy Auth.

    Azure App Service Authentication (Easy Auth) inyecta información del
    usuario autenticado en headers HTTP. Este método extrae el email.

    Args:
        req: Objeto HttpRequest de Azure Functions.

    Returns:
        Email del usuario autenticado, o None si no está autenticado.

    Example:
        >>> email = obtener_email_usuario(req)
        >>> if email:
        ...     print(f"Usuario: {email}")
    """
    # Header principal usado por Easy Auth con Microsoft
    email = req.headers.get('X-MS-CLIENT-PRINCIPAL-NAME')

    if not email:
        # Fallback: header alternativo en algunos entornos
        email = req.headers.get('X-MS-CLIENT-PRINCIPAL-ID')

    return email


def validar_email_permitido(email: str, emails_permitidos: list[str]) -> bool:
    """
    Verifica si un email está en la lista de emails permitidos.

    La comparación es case-insensitive para evitar problemas con
    mayúsculas/minúsculas.

    Args:
        email: Email del usuario a validar.
        emails_permitidos: Lista de emails autorizados.

    Returns:
        True si el email está permitido, False en caso contrario.

    Example:
        >>> emails = ["usuario@outlook.com", "admin@gmail.com"]
        >>> validar_email_permitido("USUARIO@outlook.com", emails)
        True
        >>> validar_email_permitido("otro@gmail.com", emails)
        False
    """
    if not email or not emails_permitidos:
        return False

    email_normalizado = email.lower().strip()
    emails_normalizados = [e.lower().strip() for e in emails_permitidos]

    return email_normalizado in emails_normalizados


def validar_autenticacion(
    req: HttpRequest,
    emails_permitidos: list[str]
) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Valida la autenticación completa del usuario.

    Verifica:
    1. Que el usuario esté autenticado con Microsoft (Easy Auth)
    2. Que el email del usuario esté en la lista de permitidos

    Args:
        req: Objeto HttpRequest de Azure Functions.
        emails_permitidos: Lista de emails autorizados para este endpoint.

    Returns:
        Tupla (es_valido, email_usuario, mensaje_error):
        - es_valido: True si el usuario está autenticado y autorizado
        - email_usuario: Email del usuario (si está autenticado)
        - mensaje_error: Mensaje de error descriptivo (si no es válido)

    Example:
        >>> emails = ["admin@outlook.com"]
        >>> es_valido, email, error = validar_autenticacion(req, emails)
        >>> if not es_valido:
        ...     return func.HttpResponse(error, status_code=403)
    """
    # 1. Verificar autenticación Microsoft
    email_usuario = obtener_email_usuario(req)

    if not email_usuario:
        logging.warning("Intento de acceso sin autenticación Microsoft")
        return False, None, "Autenticación Microsoft requerida"

    # 2. Verificar email en lista de permitidos
    if not validar_email_permitido(email_usuario, emails_permitidos):
        logging.warning(
            f"Acceso denegado para usuario no autorizado: {email_usuario}"
        )
        return False, email_usuario, "Acceso denegado: usuario no autorizado"

    # 3. Usuario válido y autorizado
    logging.info(f"Usuario autenticado y autorizado: {email_usuario}")
    return True, email_usuario, None

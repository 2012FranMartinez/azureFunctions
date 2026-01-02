"""
Módulo para cargar la lista de emails permitidos.

Carga la configuración de emails autorizados desde múltiples fuentes
con prioridad: variable de entorno > archivo JSON > fallback vacío.
"""

import os
import json
import logging
from typing import List
from pathlib import Path


def cargar_emails_permitidos() -> List[str]:
    """
    Carga la lista de emails permitidos desde configuración.

    Intenta cargar los emails en el siguiente orden de prioridad:
    1. Variable de entorno ALLOWED_EMAILS (separados por comas)
    2. Archivo allowed_emails.json en el directorio raíz
    3. Lista vacía (fallback)

    Returns:
        Lista de emails permitidos (normalizados a lowercase).

    Example:
        >>> emails = cargar_emails_permitidos()
        >>> print(emails)
        ['admin@outlook.com', 'user@gmail.com']
    """
    # 1. Intentar desde variable de entorno
    emails_env = os.environ.get("ALLOWED_EMAILS")
    if emails_env:
        emails = [e.strip().lower() for e in emails_env.split(",") if e.strip()]
        logging.info(f"Emails cargados desde variable de entorno: {len(emails)}")
        return emails

    # 2. Intentar desde archivo JSON
    try:
        archivo_path = Path(__file__).parent.parent / "allowed_emails.json"

        if archivo_path.exists():
            with open(archivo_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                emails = data.get("allowed_emails", [])
                emails = [e.strip().lower() for e in emails if e.strip()]
                logging.info(f"Emails cargados desde archivo JSON: {len(emails)}")
                return emails
        else:
            logging.warning(f"Archivo allowed_emails.json no encontrado: {archivo_path}")

    except Exception as e:
        logging.error(f"Error al cargar allowed_emails.json: {e}")

    # 3. Fallback: lista vacía
    logging.warning("No se encontraron emails permitidos. Acceso bloqueado por defecto.")
    return []

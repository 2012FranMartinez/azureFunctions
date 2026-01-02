"""
Cliente para Microsoft Graph API.

Gestiona autenticación y operaciones con calendario/email de Outlook.
"""

from azure.identity import ClientSecretCredential
from msgraph_core import GraphClient as MSGraphClient
from typing import List, Dict, Optional
import logging


class GraphClient:
    """Cliente Microsoft Graph API."""

    def __init__(self, tenant_id: str, client_id: str, client_secret: str):
        """
        Inicializa cliente Graph API.

        Args:
            tenant_id: ID del tenant Azure AD
            client_id: ID de la aplicación registrada
            client_secret: Secreto del cliente
        """
        self.tenant_id = tenant_id
        self.client_id = client_id
        credential = ClientSecretCredential(
            tenant_id=tenant_id,
            client_id=client_id,
            client_secret=client_secret
        )
        scopes = ['https://graph.microsoft.com/.default']
        self.client = MSGraphClient(credential=credential, scopes=scopes)

    async def get_user_events(
        self, user_email: str, start_date: str, end_date: str
    ) -> List[Dict]:
        """
        Obtiene eventos del calendario del usuario.

        Args:
            user_email: Email del usuario
            start_date: Fecha inicio (ISO format)
            end_date: Fecha fin (ISO format)

        Returns:
            Lista de eventos del calendario
        """
        endpoint = f'/users/{user_email}/calendar/events'
        params = {
            '$filter': f"start/dateTime ge '{start_date}' and end/dateTime le '{end_date}'",
            '$select': 'subject,start,end,location,attendees,categories,id,bodyPreview',
            '$orderby': 'start/dateTime'
        }

        try:
            response = await self.client.get(endpoint, params=params)
            return response.json().get('value', [])
        except Exception as e:
            logging.error(f"Error obteniendo eventos: {e}")
            raise

    async def get_event_attachments(
        self, user_email: str, event_id: str
    ) -> List[Dict]:
        """
        Obtiene adjuntos de un evento específico.

        Args:
            user_email: Email del usuario
            event_id: ID del evento

        Returns:
            Lista de adjuntos del evento
        """
        endpoint = f'/users/{user_email}/events/{event_id}/attachments'

        try:
            response = await self.client.get(endpoint)
            return response.json().get('value', [])
        except Exception as e:
            logging.error(f"Error obteniendo adjuntos del evento {event_id}: {e}")
            return []

    async def download_attachment(
        self, user_email: str, event_id: str, attachment_id: str
    ) -> Optional[bytes]:
        """
        Descarga contenido binario de un adjunto.

        Args:
            user_email: Email del usuario
            event_id: ID del evento
            attachment_id: ID del adjunto

        Returns:
            Contenido binario del adjunto o None si falla
        """
        endpoint = f'/users/{user_email}/events/{event_id}/attachments/{attachment_id}/$value'

        try:
            response = await self.client.get(endpoint)
            return response.content
        except Exception as e:
            logging.error(f"Error descargando adjunto {attachment_id}: {e}")
            return None

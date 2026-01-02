"""
Módulo para obtener eventos del calendario de Outlook.

Filtra eventos por fecha y categoría.
"""

from typing import List, Dict
from datetime import datetime, timedelta
import logging


class EventFetcher:
    """Gestor de eventos de calendario."""

    def __init__(self, graph_client, user_email: str, interview_category: str):
        """
        Inicializa el fetcher de eventos.

        Args:
            graph_client: Cliente Microsoft Graph
            user_email: Email del usuario
            interview_category: Nombre de categoría para entrevistas
        """
        self.graph_client = graph_client
        self.user_email = user_email
        self.interview_category = interview_category

    async def get_today_events(self) -> Dict[str, List]:
        """
        Obtiene eventos del día actual.

        Returns:
            Dict con 'normal_events' e 'interview_events'
        """
        today = datetime.now()
        start_date = today.replace(hour=0, minute=0, second=0).isoformat()
        end_date = today.replace(hour=23, minute=59, second=59).isoformat()

        return await self._get_and_classify_events(start_date, end_date)

    async def get_week_events(self) -> Dict[str, Dict]:
        """
        Obtiene eventos de la semana.

        Returns:
            Dict agrupado por día
        """
        today = datetime.now()
        start_date = today.replace(hour=0, minute=0, second=0)
        end_date = (start_date + timedelta(days=7)).isoformat()
        start_date = start_date.isoformat()

        all_events = await self.graph_client.get_user_events(
            self.user_email, start_date, end_date
        )

        # Agrupar por día
        events_by_day = {}
        for event in all_events:
            event_date = event['start']['dateTime'][:10]
            if event_date not in events_by_day:
                events_by_day[event_date] = {'normal': [], 'interviews': []}

            if self._is_interview(event):
                events_by_day[event_date]['interviews'].append(event)
            else:
                events_by_day[event_date]['normal'].append(event)

        return events_by_day

    async def _get_and_classify_events(
        self, start_date: str, end_date: str
    ) -> Dict[str, List]:
        """Obtiene y clasifica eventos en normales y entrevistas."""
        all_events = await self.graph_client.get_user_events(
            self.user_email, start_date, end_date
        )

        normal_events = []
        interview_events = []

        for event in all_events:
            if self._is_interview(event):
                interview_events.append(event)
            else:
                normal_events.append(event)

        logging.info(
            f"Eventos obtenidos: {len(normal_events)} normales, "
            f"{len(interview_events)} entrevistas"
        )

        return {
            'normal_events': normal_events,
            'interview_events': interview_events
        }

    def _is_interview(self, event: Dict) -> bool:
        """
        Determina si un evento es una entrevista.

        Args:
            event: Objeto evento de Graph API

        Returns:
            True si el evento tiene la categoría de entrevista
        """
        categories = event.get('categories', [])
        return self.interview_category in categories

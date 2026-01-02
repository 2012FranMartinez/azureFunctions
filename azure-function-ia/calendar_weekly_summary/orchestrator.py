"""
Orquestador del proceso de resumen semanal de calendario.

Similar al diario pero procesa eventos de toda la semana.
"""

import logging
from datetime import datetime
from calendar_shared.graph_client import GraphClient
from calendar_shared.event_fetcher import EventFetcher
from calendar_shared.cv_processor import CVProcessor
from calendar_shared.interview_analyzer import InterviewAnalyzer
from calendar_shared.email_builder import EmailBuilder


class WeeklySummaryOrchestrator:
    """Orquestador del resumen semanal."""

    def __init__(self, config):
        """
        Inicializa el orquestador.

        Args:
            config: Objeto de configuración con variables de entorno
        """
        self.config = config
        self.graph_client = GraphClient(
            tenant_id=config.GRAPH_TENANT_ID,
            client_id=config.GRAPH_CLIENT_ID,
            client_secret=config.GRAPH_CLIENT_SECRET
        )
        self.event_fetcher = EventFetcher(
            graph_client=self.graph_client,
            user_email=config.GRAPH_USER_EMAIL,
            interview_category=config.INTERVIEW_CATEGORY
        )
        self.cv_processor = CVProcessor()
        self.interview_analyzer = InterviewAnalyzer(
            groq_api_key=config.GROQ_API_KEY
        )
        self.email_builder = EmailBuilder()

    async def run(self):
        """Ejecuta el flujo completo del resumen semanal."""
        logging.info("Iniciando resumen semanal de calendario...")

        # 1. Obtener eventos de la semana
        events_by_day = await self.event_fetcher.get_week_events()

        # 2. Procesar entrevistas de toda la semana (similar a daily)
        # TODO: Implementar procesamiento de CVs para semana

        # 3. Generar email HTML
        html_body = self.email_builder.build_weekly_summary(events_by_day)

        # 4. TODO: Enviar email
        logging.info("Resumen semanal completado exitosamente")

        return {"status": "success", "days": len(events_by_day)}

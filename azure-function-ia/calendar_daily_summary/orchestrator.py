"""
Orquestador del proceso de resumen diario de calendario.

Coordina: obtención eventos → análisis CVs → generación email → envío.
"""

import logging
from datetime import datetime
from typing import List, Dict
from calendar_shared.graph_client import GraphClient
from calendar_shared.event_fetcher import EventFetcher
from calendar_shared.cv_processor import CVProcessor
from calendar_shared.interview_analyzer import InterviewAnalyzer
from calendar_shared.email_builder import EmailBuilder


class DailySummaryOrchestrator:
    """Orquestador del resumen diario."""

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
        """Ejecuta el flujo completo del resumen diario."""
        logging.info("Iniciando resumen diario de calendario...")

        # 1. Obtener eventos del día
        events = await self.event_fetcher.get_today_events()
        logging.info(
            f"Eventos obtenidos: {len(events['normal_events'])} normales, "
            f"{len(events['interview_events'])} entrevistas"
        )

        # 2. Procesar entrevistas (CVs)
        interview_data = await self._process_interviews(events['interview_events'])

        # 3. Generar email HTML
        today = datetime.now().strftime("%Y-%m-%d")
        html_body = self.email_builder.build_daily_summary(
            date=today,
            normal_events=events['normal_events'],
            interview_events=interview_data
        )

        # 4. TODO: Enviar email (pendiente implementar método send_email en GraphClient)
        logging.info(f"Email generado para {self.config.RECIPIENT_EMAIL}")
        logging.info("Resumen diario completado exitosamente")

        return {"status": "success", "events_count": len(events['normal_events']) + len(events['interview_events'])}

    async def _process_interviews(self, interview_events: List) -> List[Dict]:
        """
        Procesa eventos de entrevista: descarga CVs y analiza.

        Args:
            interview_events: Lista de eventos marcados como entrevistas

        Returns:
            Lista de eventos con análisis de CVs incluido
        """
        processed_interviews = []

        for event in interview_events:
            interview_data = {'event': event, 'analysis': None}

            try:
                # Obtener adjuntos del evento
                attachments = await self.graph_client.get_event_attachments(
                    self.config.GRAPH_USER_EMAIL, event['id']
                )

                if not attachments:
                    logging.warning(f"Evento {event['subject']} sin adjuntos")
                    processed_interviews.append(interview_data)
                    continue

                # Procesar primer adjunto (CV)
                attachment = attachments[0]
                cv_bytes = await self.graph_client.download_attachment(
                    self.config.GRAPH_USER_EMAIL,
                    event['id'],
                    attachment['id']
                )

                if cv_bytes:
                    # Extraer texto del CV
                    cv_text = self.cv_processor.extract_text(
                        cv_bytes, attachment['name']
                    )

                    # Analizar con IA
                    analysis = self.interview_analyzer.analyze_cv(
                        cv_text, event.get('subject', 'Candidato')
                    )
                    interview_data['analysis'] = analysis

            except Exception as e:
                logging.error(f"Error procesando entrevista {event['subject']}: {e}")

            processed_interviews.append(interview_data)

        return processed_interviews

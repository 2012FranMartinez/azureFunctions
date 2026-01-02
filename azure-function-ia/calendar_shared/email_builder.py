"""
Constructor de emails HTML para resúmenes de calendario.

Genera emails enriquecidos con secciones colapsables.
"""

from typing import List, Dict
from datetime import datetime


class EmailBuilder:
    """Generador de emails HTML."""

    def build_daily_summary(
        self, date: str, normal_events: List, interview_events: List[Dict]
    ) -> str:
        """
        Construye email HTML para resumen diario.

        Args:
            date: Fecha del resumen
            normal_events: Lista de eventos normales
            interview_events: Lista de eventos de entrevista con análisis

        Returns:
            HTML completo del email
        """
        total_events = len(normal_events) + len(interview_events)

        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #0078d4; color: white; padding: 20px; }}
                .summary {{ background-color: #f3f2f1; padding: 15px; margin: 20px 0; }}
                .event {{ border-left: 4px solid #0078d4; padding: 15px; margin: 10px 0; }}
                .interview {{ border-left: 4px solid: #d13438; padding: 15px; margin: 10px 0; }}
                .analysis {{ background-color: #fff4ce; padding: 10px; margin-top: 10px; }}
                h1 {{ margin: 0; }}
                h2 {{ color: #0078d4; }}
                h3 {{ color: #323130; }}
                ul {{ margin: 5px 0; }}
                .footer {{ text-align: center; color: #8a8886; padding: 20px; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>📅 Tu Agenda para Hoy</h1>
                <p>{date}</p>
            </div>

            <div class="summary">
                <h2>Resumen Ejecutivo</h2>
                <p><strong>Total de reuniones:</strong> {total_events}</p>
                <p><strong>Reuniones normales:</strong> {len(normal_events)}</p>
                <p><strong>Entrevistas:</strong> {len(interview_events)}</p>
            </div>
        """

        # Eventos normales
        if normal_events:
            html += "<h2>📌 Reuniones del Día</h2>"
            for event in normal_events:
                html += self._build_normal_event_section(event)

        # Entrevistas
        if interview_events:
            html += "<h2>🎯 Entrevistas Programadas</h2>"
            for interview_data in interview_events:
                html += self._build_interview_section(interview_data)

        if not normal_events and not interview_events:
            html += "<p><em>No tienes reuniones programadas para hoy. ¡Disfruta tu día!</em></p>"

        html += """
            <div class="footer">
                <p>🤖 Generado automáticamente por Azure Functions + Groq AI</p>
            </div>
        </body>
        </html>
        """

        return html

    def build_weekly_summary(self, events_by_day: Dict) -> str:
        """
        Construye email HTML para resumen semanal.

        Args:
            events_by_day: Dict con eventos agrupados por día

        Returns:
            HTML completo del email
        """
        html = """
        <html>
        <head><style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .header { background-color: #0078d4; color: white; padding: 20px; }
            .day-section { margin: 20px 0; padding: 15px; border: 1px solid #edebe9; }
        </style></head>
        <body>
            <div class="header"><h1>📅 Tu Semana por Delante</h1></div>
        """

        for day, events in sorted(events_by_day.items()):
            html += f"<div class='day-section'><h2>{day}</h2>"
            # Aquí iría la lógica similar al daily_summary
            html += "</div>"

        html += "</body></html>"
        return html

    def _build_interview_section(self, interview_data: Dict) -> str:
        """Genera sección HTML para una entrevista."""
        event = interview_data['event']
        analysis = interview_data.get('analysis', {})

        html = f"""
        <div class="interview">
            <h3>🎯 {event.get('subject', 'Entrevista')}</h3>
            <p><strong>Hora:</strong> {event['start']['dateTime']}</p>
            <div class="analysis">
                <h4>Análisis del Candidato</h4>
                <p>{analysis.get('overview', 'No disponible')}</p>
                <h4>Fortalezas:</h4>
                <ul>{''.join([f'<li>{f}</li>' for f in analysis.get('fortalezas', [])])}</ul>
                <h4>Preguntas Sugeridas:</h4>
                <ul>{''.join([f'<li>{p}</li>' for p in analysis.get('preguntas', [])])}</ul>
            </div>
        </div>
        """
        return html

    def _build_normal_event_section(self, event: Dict) -> str:
        """Genera sección HTML para evento normal."""
        return f"""
        <div class="event">
            <h3>{event.get('subject', 'Sin título')}</h3>
            <p><strong>Hora:</strong> {event['start']['dateTime']}</p>
            <p><strong>Ubicación:</strong> {event.get('location', {}).get('displayName', 'No especificada')}</p>
        </div>
        """

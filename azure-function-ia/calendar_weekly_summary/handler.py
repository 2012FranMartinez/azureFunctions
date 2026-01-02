"""
Azure Function Timer Trigger para resumen semanal de calendario.

Se ejecuta cada lunes a las 7:30 AM.
"""

import azure.functions as func
import logging
from .orchestrator import WeeklySummaryOrchestrator
from shared.config import Config


async def main(mytimer: func.TimerRequest) -> None:
    """
    Handler del timer trigger semanal.

    Args:
        mytimer: Objeto timer de Azure Functions
    """
    logging.info("🕐 Timer trigger semanal iniciado (Lunes 7:30 AM)")

    if mytimer.past_due:
        logging.warning("El timer trigger está retrasado")

    try:
        config = Config()
        orchestrator = WeeklySummaryOrchestrator(config)
        result = await orchestrator.run()

        logging.info(f"✅ Resumen semanal enviado: {result}")

    except Exception as e:
        logging.error(f"❌ Error en resumen semanal: {e}", exc_info=True)
        raise

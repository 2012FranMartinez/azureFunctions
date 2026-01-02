"""
Azure Function Timer Trigger para resumen diario de calendario.

Se ejecuta todos los días a las 7:30 AM.
"""

import azure.functions as func
import logging
from .orchestrator import DailySummaryOrchestrator
from shared.config import Config


async def main(mytimer: func.TimerRequest) -> None:
    """
    Handler del timer trigger diario.

    Args:
        mytimer: Objeto timer de Azure Functions
    """
    logging.info("🕐 Timer trigger diario iniciado")

    if mytimer.past_due:
        logging.warning("El timer trigger está retrasado")

    try:
        config = Config()
        orchestrator = DailySummaryOrchestrator(config)
        result = await orchestrator.run()

        logging.info(f"✅ Resumen diario enviado: {result}")

    except Exception as e:
        logging.error(f"❌ Error en resumen diario: {e}", exc_info=True)
        raise

"""
Punto de entrada principal de Azure Functions.

Este módulo registra todos los endpoints HTTP y timer triggers de la aplicación,
delegando la lógica de negocio a sus respectivos handlers modulares.
"""

import azure.functions as func
import logging
from llm_generator import llm_generator_handler

app = func.FunctionApp()


# ========== HTTP Endpoints ==========

@app.route(route="llmgenerator", auth_level=func.AuthLevel.FUNCTION)
def llmgenerator(req: func.HttpRequest) -> func.HttpResponse:
    """
    Endpoint de generación de respuestas LLM con Groq API.

    Seguridad: Requiere Function Key en la URL (?code=xxx).
    """
    return llm_generator_handler(req)


@app.route(route="test/daily-summary", auth_level=func.AuthLevel.ANONYMOUS, methods=["GET", "POST"])
async def test_daily_summary(req: func.HttpRequest) -> func.HttpResponse:
    """
    Endpoint de prueba para ejecutar resumen diario manualmente.

    URL: GET /api/test/daily-summary
    """
    from calendar_daily_summary.orchestrator import DailySummaryOrchestrator
    from shared.config import Config

    logging.info("🧪 Ejecutando resumen diario manualmente (test)")

    try:
        config = Config()
        orchestrator = DailySummaryOrchestrator(config)
        result = await orchestrator.run()

        return func.HttpResponse(
            f"✅ Resumen diario ejecutado exitosamente.\n\nResultado: {result}\n\nRevisa tu email.",
            status_code=200
        )
    except Exception as e:
        logging.error(f"Error en test manual: {e}", exc_info=True)
        return func.HttpResponse(
            f"❌ Error: {str(e)}",
            status_code=500
        )


@app.route(route="test/weekly-summary", auth_level=func.AuthLevel.ANONYMOUS, methods=["GET", "POST"])
async def test_weekly_summary(req: func.HttpRequest) -> func.HttpResponse:
    """
    Endpoint de prueba para ejecutar resumen semanal manualmente.

    URL: GET /api/test/weekly-summary
    """
    from calendar_weekly_summary.orchestrator import WeeklySummaryOrchestrator
    from shared.config import Config

    logging.info("🧪 Ejecutando resumen semanal manualmente (test)")

    try:
        config = Config()
        orchestrator = WeeklySummaryOrchestrator(config)
        result = await orchestrator.run()

        return func.HttpResponse(
            f"✅ Resumen semanal ejecutado exitosamente.\n\nResultado: {result}\n\nRevisa tu email.",
            status_code=200
        )
    except Exception as e:
        logging.error(f"Error en test manual: {e}", exc_info=True)
        return func.HttpResponse(
            f"❌ Error: {str(e)}",
            status_code=500
        )


# ========== Timer Triggers ==========

@app.timer_trigger(schedule="0 30 7 * * *", arg_name="mytimer", run_on_startup=False)
async def calendar_daily_summary(mytimer: func.TimerRequest):
    """
    Timer trigger diario para resumen de calendario.

    Se ejecuta todos los días a las 7:30 AM (hora del servidor).
    Schedule: 0 30 7 * * * (formato CRON)
    """
    from calendar_daily_summary.handler import main
    await main(mytimer)


@app.timer_trigger(schedule="0 30 7 * * MON", arg_name="mytimer", run_on_startup=False)
async def calendar_weekly_summary(mytimer: func.TimerRequest):
    """
    Timer trigger semanal para resumen de calendario.

    Se ejecuta cada lunes a las 7:30 AM (hora del servidor).
    Schedule: 0 30 7 * * MON (formato CRON)
    """
    from calendar_weekly_summary.handler import main
    await main(mytimer)

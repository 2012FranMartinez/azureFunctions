"""
Handler para el endpoint de generación LLM.

Maneja requests HTTP para generar respuestas usando Groq API,
validando entrada y manejando errores apropiadamente.
"""

import logging
import azure.functions as func
from shared.config import obtener_variable_entorno
from shared.responses import crear_respuesta_error, crear_respuesta_exitosa
from .validator import validar_llm_request
from .groq_client import GroqClient


def llm_generator_handler(req: func.HttpRequest) -> func.HttpResponse:
    """
    Procesa requests para generar respuestas LLM con Groq.

    Este endpoint acepta un prompt en el body JSON y opcionalmente
    un modelo específico a utilizar.

    Args:
        req: Objeto HttpRequest de Azure Functions con la petición.

    Returns:
        HttpResponse con la respuesta generada por el LLM o un mensaje de error.

    Example:
        POST /api/llmgenerator
        Body: {"prompt": "¿Qué es Python?"}
        -> "Python es un lenguaje de programación..."

        POST /api/llmgenerator
        Body: {"prompt": "Explica Azure", "model": "llama-3.3-70b-versatile"}
        -> "Azure es la plataforma de nube de Microsoft..."
    """
    logging.info("LLM generator function processed a request.")

    try:
        # 1. Validar API key
        api_key = obtener_variable_entorno("GROQ_API_KEY")
        if not api_key:
            return crear_respuesta_error("GROQ_API_KEY no configurada", 500)

        # 2. Obtener y validar body
        req_body = req.get_json()
        es_valido, llm_request, error = validar_llm_request(req_body)

        if not es_valido:
            return crear_respuesta_error(error, 400)

        # 3. Generar respuesta con Groq
        client = GroqClient(api_key)
        respuesta = client.generar_respuesta(
            llm_request.prompt,
            llm_request.model
        )

        return crear_respuesta_exitosa(respuesta)

    except Exception as e:
        logging.error(f"Error en llm_generator_handler: {str(e)}")
        return crear_respuesta_error(str(e), 500)

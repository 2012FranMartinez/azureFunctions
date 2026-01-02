"""
Cliente para interactuar con Groq API.

Encapsula la lógica de comunicación con la API de Groq para generar
respuestas de modelos de lenguaje.
"""

import logging
from groq import Groq
from typing import Optional


class GroqClient:
    """
    Cliente para generar respuestas usando Groq API.

    Esta clase maneja la inicialización del cliente Groq y la generación
    de respuestas usando modelos de lenguaje.

    Attributes:
        api_key: Clave de API para autenticación con Groq.
        modelo_por_defecto: Modelo LLM a usar si no se especifica otro.
    """

    def __init__(self, api_key: str, modelo_por_defecto: str = "llama-3.3-70b-versatile"):
        """
        Inicializa el cliente de Groq.

        Args:
            api_key: Clave de API de Groq.
            modelo_por_defecto: Modelo a usar por defecto.

        Raises:
            ValueError: Si la API key está vacía.
        """
        if not api_key:
            raise ValueError("La API key de Groq no puede estar vacía")

        self.api_key = api_key
        self.modelo_por_defecto = modelo_por_defecto
        self._client = Groq(api_key=api_key)

    def generar_respuesta(
        self,
        prompt: str,
        modelo: Optional[str] = None,
        temperatura: float = 0.7,
        max_tokens: int = 500,
    ) -> str:
        """
        Genera una respuesta usando el modelo LLM de Groq.

        Args:
            prompt: Texto de entrada del usuario para el LLM.
            modelo: Nombre del modelo a utilizar. Si es None, usa el modelo por defecto.
            temperatura: Valor de temperatura para la generación (0.0-1.0).
            max_tokens: Máximo número de tokens a generar.

        Returns:
            Texto de respuesta generado por el modelo LLM.

        Raises:
            Exception: Si hay un error en la comunicación con Groq API.

        Example:
            >>> client = GroqClient("gsk_...")
            >>> client.generar_respuesta("¿Qué es Python?")
            'Python es un lenguaje de programación...'
        """
        modelo_a_usar = modelo or self.modelo_por_defecto

        logging.info(f"Generando respuesta con modelo: {modelo_a_usar}")

        resultado = self._client.chat.completions.create(
            model=modelo_a_usar,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperatura,
            max_tokens=max_tokens,
        )

        return resultado.choices[0].message.content

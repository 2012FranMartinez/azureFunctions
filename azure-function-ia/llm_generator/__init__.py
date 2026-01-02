"""
Módulo de generación de respuestas LLM con Groq API.

Proporciona funcionalidad para generar respuestas usando modelos de
lenguaje de Groq, con validación de entrada y manejo de errores.
"""

from .handler import llm_generator_handler

__all__ = ["llm_generator_handler"]

"""
Módulo de validación para requests del LLM generator.

Valida los parámetros de entrada de las peticiones al endpoint LLM usando
Pydantic para asegurar type safety y validación robusta.
"""

from typing import Optional
from pydantic import BaseModel, Field, ValidationError


class LLMRequest(BaseModel):
    """
    Modelo de validación para requests del endpoint LLM.

    Attributes:
        prompt: Texto de entrada del usuario para el LLM.
        model: Nombre del modelo de Groq a utilizar (opcional).
    """

    prompt: str = Field(
        ...,
        min_length=1,
        description="Prompt para el modelo LLM",
        examples=["¿Qué es Python?", "Explica Azure Functions"]
    )

    model: Optional[str] = Field(
        default=None,
        description="Modelo de Groq a utilizar (opcional)",
        examples=["llama-3.3-70b-versatile"]
    )

    class Config:
        """Configuración del modelo Pydantic."""
        json_schema_extra = {
            "examples": [
                {
                    "prompt": "¿Qué es Python?",
                    "model": "llama-3.3-70b-versatile"
                },
                {
                    "prompt": "Explica qué son las Azure Functions"
                }
            ]
        }


def validar_llm_request(data: dict) -> tuple[bool, Optional[LLMRequest], Optional[str]]:
    """
    Valida un request LLM usando Pydantic.

    Args:
        data: Diccionario con el body del request HTTP.

    Returns:
        Tupla con:
        - bool: True si la validación es exitosa, False si hay error.
        - Optional[LLMRequest]: Objeto validado (si es exitoso) o None.
        - Optional[str]: Mensaje de error (si hay error) o None.

    Example:
        >>> validar_llm_request({"prompt": "Hola"})
        (True, LLMRequest(prompt="Hola", model=None), None)

        >>> validar_llm_request({})
        (False, None, "Field required [prompt]")
    """
    try:
        request = LLMRequest(**data)
        return True, request, None
    except ValidationError as e:
        # Extraer el primer error para simplicidad
        primer_error = e.errors()[0]
        campo = primer_error["loc"][0]
        mensaje = primer_error["msg"]
        error_msg = f"Campo '{campo}': {mensaje}"
        return False, None, error_msg

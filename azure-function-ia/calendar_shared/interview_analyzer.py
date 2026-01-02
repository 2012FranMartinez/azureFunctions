"""
Analizador de CVs para entrevistas usando IA (Groq).

Genera overview del candidato y preguntas de entrevista.
"""

from groq import Groq
import json
from typing import Dict
import logging


class InterviewAnalyzer:
    """Analizador de CVs con IA."""

    SYSTEM_PROMPT = """Eres un reclutador técnico experto. Analiza el CV proporcionado y genera:

1. Overview ejecutivo del candidato (2-3 párrafos)
2. Puntos fuertes (3-5 items)
3. Puntos débiles o áreas de mejora (2-3 items)
4. 8-10 preguntas técnicas específicas para la entrevista

Responde ÚNICAMENTE en formato JSON válido:
{
  "overview": "...",
  "fortalezas": ["...", "..."],
  "debilidades": ["...", "..."],
  "preguntas": ["...", "..."]
}"""

    def __init__(self, groq_api_key: str, model: str = "llama-3.3-70b-versatile"):
        """
        Inicializa el analizador.

        Args:
            groq_api_key: API key de Groq
            model: Modelo a utilizar
        """
        self.client = Groq(api_key=groq_api_key)
        self.model = model

    def analyze_cv(self, cv_text: str, candidate_name: str = "Candidato") -> Dict:
        """
        Analiza un CV y genera insights para entrevista.

        Args:
            cv_text: Texto extraído del CV
            candidate_name: Nombre del candidato

        Returns:
            Dict con análisis estructurado
        """
        try:
            logging.info(f"Analizando CV de {candidate_name} con Groq...")

            user_prompt = f"Analiza el siguiente CV del candidato {candidate_name}:\n\n{cv_text}"

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )

            content = response.choices[0].message.content
            analysis = json.loads(content)

            logging.info(f"Análisis completado para {candidate_name}")
            return analysis

        except json.JSONDecodeError as e:
            logging.error(f"Error parseando JSON de Groq: {e}")
            return self._get_fallback_analysis(candidate_name)
        except Exception as e:
            logging.error(f"Error analizando CV con Groq: {e}")
            return self._get_fallback_analysis(candidate_name)

    def _get_fallback_analysis(self, candidate_name: str) -> Dict:
        """Retorna análisis por defecto en caso de error."""
        return {
            "overview": f"No se pudo analizar el CV de {candidate_name} automáticamente.",
            "fortalezas": ["CV adjunto disponible para revisión manual"],
            "debilidades": ["Análisis automático no disponible"],
            "preguntas": [
                "Cuéntame sobre tu experiencia profesional",
                "¿Cuáles son tus principales fortalezas técnicas?",
                "Describe un proyecto desafiante en el que hayas trabajado"
            ]
        }

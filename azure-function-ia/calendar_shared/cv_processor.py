"""
Procesador de CVs para extracción de texto.

Soporta formatos PDF y DOCX.
"""

import io
import PyPDF2
from docx import Document
from typing import Optional
import logging


class CVProcessor:
    """Extractor de texto de CVs."""

    MAX_SIZE_MB = 10

    def extract_text(self, file_bytes: bytes, filename: str) -> Optional[str]:
        """
        Extrae texto de un CV (PDF o DOCX).

        Args:
            file_bytes: Contenido binario del archivo
            filename: Nombre del archivo

        Returns:
            Texto extraído o None si falla

        Raises:
            ValueError: Si el archivo excede el tamaño máximo
        """
        size_mb = len(file_bytes) / (1024 * 1024)
        if size_mb > self.MAX_SIZE_MB:
            raise ValueError(f"Archivo excede {self.MAX_SIZE_MB}MB")

        extension = filename.lower().split('.')[-1]

        if extension == 'pdf':
            return self._extract_from_pdf(file_bytes)
        elif extension in ['docx', 'doc']:
            return self._extract_from_docx(file_bytes)
        else:
            raise ValueError(f"Formato no soportado: {extension}")

    def _extract_from_pdf(self, file_bytes: bytes) -> str:
        """
        Extrae texto de PDF usando PyPDF2.

        Args:
            file_bytes: Contenido binario del PDF

        Returns:
            Texto extraído del PDF
        """
        try:
            pdf_file = io.BytesIO(file_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)

            text_parts = []
            for page in pdf_reader.pages:
                text_parts.append(page.extract_text())

            text = '\n'.join(text_parts)
            logging.info(f"Texto extraído de PDF: {len(text)} caracteres")
            return text

        except Exception as e:
            logging.error(f"Error extrayendo texto de PDF: {e}")
            raise

    def _extract_from_docx(self, file_bytes: bytes) -> str:
        """
        Extrae texto de DOCX usando python-docx.

        Args:
            file_bytes: Contenido binario del DOCX

        Returns:
            Texto extraído del DOCX
        """
        try:
            docx_file = io.BytesIO(file_bytes)
            doc = Document(docx_file)

            text_parts = []
            for paragraph in doc.paragraphs:
                text_parts.append(paragraph.text)

            text = '\n'.join(text_parts)
            logging.info(f"Texto extraído de DOCX: {len(text)} caracteres")
            return text

        except Exception as e:
            logging.error(f"Error extrayendo texto de DOCX: {e}")
            raise

"""Reconocimiento OCR de operaciones matemáticas con EasyOCR.

Recibe la imagen ya procesada por ``image_processor`` y devuelve la
expresión detectada junto con su información de confianza. Este módulo
solo reconoce y normaliza símbolos contemplados; no valida la gramática
ni calcula resultados (eso corresponde a ``math_solver``).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

_LANGUAGES = ("es", "en")

# Caché interna del Reader de EasyOCR: crearlo es costoso (carga los
# modelos) y solo debe hacerse una vez por proceso.
_READER: Any = None

_SYMBOL_REPLACEMENTS = str.maketrans(
    {
        "×": "*",
        "·": "*",
        "x": "*",
        "X": "*",
        "÷": "/",
        "−": "-",
        "–": "-",
    }
)


class OCRRecognitionError(RuntimeError):
    """EasyOCR no pudo procesar la imagen."""


@dataclass(frozen=True)
class OCRResult:
    """Resultado del reconocimiento OCR de una imagen.

    Attributes:
        expression: Expresión detectada tras la normalización aplicada.
        confidence: Confianza promedio de los segmentos reconocidos, o
            ``None`` si no se detectó texto.
        segments: Textos crudos reconocidos, ordenados de izquierda a
            derecha, antes de la normalización.
    """

    expression: str
    confidence: float | None
    segments: tuple[str, ...]


def normalize_expression(text: str) -> str:
    """Normaliza las variantes de símbolos contempladas en la primera versión.

    Elimina todos los espacios y sustituye únicamente: ``×``, ``·``,
    ``x``, ``X`` por ``*``; ``÷`` por ``/``; ``−`` y ``–`` por ``-``.
    El resto de caracteres (``^``, ``√``, ``,``, ``.``) se conserva tal
    cual: decidir si son válidos corresponde al solucionador.
    """
    return "".join(text.split()).translate(_SYMBOL_REPLACEMENTS)


def _get_reader() -> Any:
    """Devuelve el Reader de EasyOCR, creándolo una sola vez por proceso."""
    global _READER
    if _READER is None:
        import easyocr

        _READER = easyocr.Reader(list(_LANGUAGES), gpu=False, verbose=False)
    return _READER


def _left_edge(bounding_box: Any) -> float:
    """Extremo izquierdo de un segmento detectado."""
    return min(float(point[0]) for point in bounding_box)


def recognize_expression(image: np.ndarray, reader: Any = None) -> OCRResult:
    """Reconoce la operación matemática de una imagen procesada.

    Args:
        image: Arreglo 2D en escala de grises producido por
            ``image_processor.preprocess_image``.
        reader: Lector OCR alternativo (p. ej. en pruebas). Si es
            ``None``, se usa el Reader de EasyOCR compartido.

    Returns:
        ``OCRResult`` con la expresión normalizada, la confianza promedio
        de los segmentos (``None`` si no hubo texto) y los segmentos
        crudos ordenados de izquierda a derecha.

    Raises:
        TypeError: Si ``image`` no es un arreglo de NumPy.
        ValueError: Si ``image`` está vacía o no es 2D.
        OCRRecognitionError: Si el motor OCR no pudo procesar la imagen.
    """
    if not isinstance(image, np.ndarray):
        raise TypeError(
            "Se esperaba una imagen procesada como arreglo de numpy."
        )
    if image.size == 0 or image.ndim != 2:
        raise ValueError(
            "La imagen procesada está vacía o no es una imagen en "
            "escala de grises (2D)."
        )

    active_reader = reader if reader is not None else _get_reader()
    try:
        detections = active_reader.readtext(
            image, detail=1, paragraph=False
        )
    except Exception as exc:
        raise OCRRecognitionError(
            "EasyOCR no pudo procesar la imagen."
        ) from exc

    if not detections:
        return OCRResult(expression="", confidence=None, segments=())

    detections = sorted(detections, key=lambda item: _left_edge(item[0]))
    segments = tuple(text for _box, text, _conf in detections)
    confidence = float(
        sum(float(conf) for _box, _text, conf in detections) / len(detections)
    )
    expression = normalize_expression("".join(segments))
    return OCRResult(
        expression=expression, confidence=confidence, segments=segments
    )

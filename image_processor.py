"""Validación y preprocesamiento de imágenes para MathVision.

Recibe los bytes de la imagen cargada por la interfaz, comprueba que sea
una imagen legible y la prepara para el reconocimiento OCR: escala de
grises, reducción básica de ruido y ajuste de contraste.

Este módulo no depende de Streamlit ni de ningún componente visual.
"""

from __future__ import annotations

import cv2
import numpy as np


class ImageValidationError(ValueError):
    """La imagen recibida está vacía o no puede leerse como imagen."""


def _decode_image(image_bytes: bytes) -> np.ndarray:
    """Decodifica los bytes a una imagen en escala de grises.

    Args:
        image_bytes: Bytes de la imagen cargada (p. ej. de un archivo).

    Returns:
        Arreglo 2D de tipo ``uint8`` en escala de grises.

    Raises:
        ImageValidationError: Si los bytes están vacíos o no corresponden
            a una imagen compatible y legible.
    """
    if not image_bytes:
        raise ImageValidationError("La imagen está vacía.")

    buffer = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(buffer, cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise ImageValidationError(
            "No se pudo leer la imagen: el archivo no es una imagen "
            "compatible o está dañado."
        )
    return image


def _reduce_noise(grayscale: np.ndarray) -> np.ndarray:
    """Reduce el ruido con un desenfoque de mediana suave (3×3)."""
    return cv2.medianBlur(grayscale, 3)


def _enhance_contrast(grayscale: np.ndarray) -> np.ndarray:
    """Realza el contraste local con CLAHE."""
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(grayscale)


def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """Valida una imagen y la prepara para el reconocimiento OCR.

    Aplica, en orden: conversión a escala de grises al decodificar,
    reducción básica de ruido (mediana 3×3) y ajuste de contraste local
    (CLAHE). No se aplican binarización, redimensionado ni correcciones
    geométricas, para no alterar el contenido matemático de la imagen.

    Args:
        image_bytes: Bytes de la imagen cargada por el usuario.

    Returns:
        Arreglo 2D de tipo ``uint8`` en escala de grises, con las mismas
        dimensiones (alto × ancho) que la imagen original.

    Raises:
        ImageValidationError: Si los bytes están vacíos o no corresponden
            a una imagen compatible y legible.
    """
    grayscale = _decode_image(image_bytes)
    denoised = _reduce_noise(grayscale)
    return _enhance_contrast(denoised)

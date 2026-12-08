"""Pruebas de image_processor.py con imágenes sintéticas deterministas."""

import cv2
import numpy as np
import pytest

from image_processor import (
    ImageValidationError,
    _enhance_contrast,
    _reduce_noise,
    preprocess_image,
)


def _encode(image: np.ndarray, extension: str = ".png") -> bytes:
    """Codifica un arreglo como imagen en memoria y devuelve sus bytes."""
    success, buffer = cv2.imencode(extension, image)
    assert success
    return buffer.tobytes()


def _color_image(height: int = 40, width: int = 90) -> np.ndarray:
    """Imagen de color no cuadrada con una figura oscura."""
    image = np.full((height, width, 3), (180, 160, 140), dtype=np.uint8)
    cv2.rectangle(image, (10, 10), (width - 20, height - 10), (30, 30, 30), -1)
    return image


def test_valid_color_png_becomes_grayscale_with_same_dimensions() -> None:
    result = preprocess_image(_encode(_color_image()))

    assert result.ndim == 2
    assert result.shape == (40, 90)
    assert result.dtype == np.uint8


def test_valid_jpeg_becomes_grayscale_with_same_dimensions() -> None:
    result = preprocess_image(_encode(_color_image(), ".jpg"))

    assert result.ndim == 2
    assert result.shape == (40, 90)
    assert result.dtype == np.uint8


def test_grayscale_png_keeps_dimensions() -> None:
    gradient = np.tile(
        np.linspace(90, 165, 70, dtype=np.float32), (50, 1)
    ).round().astype(np.uint8)

    result = preprocess_image(_encode(gradient))

    assert result.shape == (50, 70)
    assert result.dtype == np.uint8


def test_empty_bytes_raise_validation_error() -> None:
    with pytest.raises(ImageValidationError, match="vacía"):
        preprocess_image(b"")


def test_non_image_bytes_raise_validation_error() -> None:
    with pytest.raises(ImageValidationError, match="No se pudo leer"):
        preprocess_image(b"esto no es una imagen")


def test_truncated_png_raises_validation_error() -> None:
    png_bytes = _encode(_color_image())

    with pytest.raises(ImageValidationError, match="No se pudo leer"):
        preprocess_image(png_bytes[:24])


def test_error_is_a_value_error() -> None:
    assert issubclass(ImageValidationError, ValueError)


def test_low_contrast_gradient_gains_std_after_preprocessing() -> None:
    gradient = np.tile(
        np.linspace(110, 145, 100, dtype=np.float32), (100, 1)
    ).round().astype(np.uint8)

    result = preprocess_image(_encode(gradient))

    assert result.std() > gradient.std()


def test_reduce_noise_lowers_std_on_flat_noisy_region() -> None:
    rng = np.random.default_rng(0)
    noise = rng.integers(-40, 41, size=(100, 100))
    flat = np.clip(128 + noise, 0, 255).astype(np.uint8)

    assert _reduce_noise(flat).std() < flat.std()


def test_enhance_contrast_expands_low_contrast_range() -> None:
    gradient = np.tile(
        np.linspace(110, 145, 100, dtype=np.float32), (100, 1)
    ).round().astype(np.uint8)

    enhanced = _enhance_contrast(gradient)

    assert enhanced.std() > gradient.std()
    assert int(enhanced.max()) - int(enhanced.min()) > int(gradient.max()) - int(
        gradient.min()
    )


def test_digits_are_preserved_and_not_inverted() -> None:
    canvas = np.full((60, 140), 255, dtype=np.uint8)
    cv2.putText(
        canvas, "12+7", (10, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.4, 0, 3
    )

    result = preprocess_image(_encode(canvas))

    text_pixels = result[canvas < 50]
    background_pixels = result[canvas > 200]
    assert text_pixels.mean() < background_pixels.mean() - 100


def test_uniform_image_does_not_fail() -> None:
    uniform = np.full((32, 32), 128, dtype=np.uint8)

    result = preprocess_image(_encode(uniform))

    assert result.shape == (32, 32)
    assert result.dtype == np.uint8

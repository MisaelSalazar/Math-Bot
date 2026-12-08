"""Pruebas de ocr_engine.py con un lector OCR falso (sin modelos reales)."""

import numpy as np
import pytest

from ocr_engine import (
    OCRRecognitionError,
    normalize_expression,
    recognize_expression,
)


def _bounding_box(left: float) -> list[list[float]]:
    """Caja de un segmento cuyo extremo izquierdo es ``left``."""
    return [
        [left, 0.0],
        [left + 10.0, 0.0],
        [left + 10.0, 10.0],
        [left, 10.0],
    ]


class FakeReader:
    """Sustituye a EasyOCR devolviendo detecciones prefijadas."""

    def __init__(self, detections: list | Exception) -> None:
        self._detections = detections
        self.calls: list[dict] = []

    def readtext(self, image, detail=1, paragraph=False):
        self.calls.append(
            {"detail": detail, "paragraph": paragraph, "image": image}
        )
        if isinstance(self._detections, Exception):
            raise self._detections
        return self._detections


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("12 + 7", "12+7"),
        ("  12   +   7  ", "12+7"),
        ("3×4", "3*4"),
        ("3x4", "3*4"),
        ("3X4", "3*4"),
        ("3·4", "3*4"),
        ("3*4", "3*4"),
        ("8÷2", "8/2"),
        ("5−2", "5-2"),
        ("5–2", "5-2"),
        ("2^3", "2^3"),
        ("√9", "√9"),
        ("2,5", "2,5"),
        ("2.5", "2.5"),
    ],
)
def test_normalize_expression(raw: str, expected: str) -> None:
    assert normalize_expression(raw) == expected


def test_segments_are_sorted_left_to_right_and_joined() -> None:
    image = np.full((20, 30), 255, dtype=np.uint8)
    reader = FakeReader(
        [
            (_bounding_box(80), "7", 0.8),
            (_bounding_box(0), "12", 0.9),
            (_bounding_box(40), "+", 0.6),
        ]
    )

    result = recognize_expression(image, reader=reader)

    assert result.expression == "12+7"
    assert result.segments == ("12", "+", "7")
    assert result.confidence == pytest.approx((0.9 + 0.6 + 0.8) / 3)


def test_raw_segments_are_kept_and_expression_is_normalized() -> None:
    image = np.full((20, 30), 255, dtype=np.uint8)
    reader = FakeReader(
        [
            (_bounding_box(0), "3×", 0.9),
            (_bounding_box(30), " 4", 0.7),
        ]
    )

    result = recognize_expression(image, reader=reader)

    assert result.expression == "3*4"
    assert result.segments == ("3×", " 4")


def test_reader_is_called_for_single_segment_detail() -> None:
    image = np.full((20, 30), 255, dtype=np.uint8)
    reader = FakeReader([(_bounding_box(0), "5", 1.0)])

    recognize_expression(image, reader=reader)

    assert len(reader.calls) == 1
    assert reader.calls[0]["detail"] == 1
    assert reader.calls[0]["paragraph"] is False


def test_no_detections_returns_empty_result() -> None:
    image = np.full((20, 30), 255, dtype=np.uint8)

    result = recognize_expression(image, reader=FakeReader([]))

    assert result.expression == ""
    assert result.confidence is None
    assert result.segments == ()


@pytest.mark.parametrize(
    "image",
    [None, "una cadena", [[255, 255], [255, 255]]],
)
def test_non_array_image_raises_type_error(image) -> None:
    with pytest.raises(TypeError, match="imagen procesada"):
        recognize_expression(image, reader=FakeReader([]))


@pytest.mark.parametrize(
    "image",
    [
        np.zeros((0, 0), dtype=np.uint8),
        np.zeros((10, 10, 3), dtype=np.uint8),
    ],
)
def test_empty_or_non_2d_image_raises_value_error(image) -> None:
    with pytest.raises(ValueError, match="escala de grises"):
        recognize_expression(image, reader=FakeReader([]))


def test_reader_failure_raises_chained_recognition_error() -> None:
    image = np.full((20, 30), 255, dtype=np.uint8)
    cause = RuntimeError("fallo simulado del motor")

    with pytest.raises(OCRRecognitionError, match="EasyOCR no pudo") as excinfo:
        recognize_expression(image, reader=FakeReader(cause))

    assert excinfo.value.__cause__ is cause

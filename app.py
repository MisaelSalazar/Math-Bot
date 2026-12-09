"""Interfaz Streamlit de MathVision.

Coordina los módulos del proyecto sin incorporar su lógica:
``image_processor`` prepara la imagen, ``ocr_engine`` reconoce la
expresión y ``math_solver`` la valida y resuelve únicamente después de
que el usuario confirme o corrija el texto detectado.
"""

from __future__ import annotations

import hashlib
import io

import streamlit as st
from PIL import Image

from image_processor import ImageValidationError, preprocess_image
from math_solver import MathSolverError, solve_expression
from ocr_engine import OCRRecognitionError, recognize_expression


def _image_key(image_bytes: bytes, filename: str) -> str:
    """Clave estable de la imagen cargada para conservar el estado."""
    digest = hashlib.sha256(image_bytes).hexdigest()
    return f"{filename}:{digest}"


def _clear_solver_output() -> None:
    """Limpia el resultado previo cuando el usuario edita la expresión."""
    st.session_state["solver_result"] = None
    st.session_state["solver_error"] = None


def _ensure_processed(image_key: str, image_bytes: bytes) -> None:
    """Procesa y reconoce una imagen nueva una sola vez por carga."""
    state = st.session_state
    if state.get("image_key") == image_key:
        return

    state["image_key"] = image_key
    state["processed_image"] = None
    state["ocr_result"] = None
    state["stage_error"] = None
    state["solver_result"] = None
    state["solver_error"] = None
    state["expression_input"] = ""

    try:
        processed = preprocess_image(image_bytes)
    except ImageValidationError as exc:
        state["stage_error"] = ("de la imagen", str(exc))
        return
    state["processed_image"] = processed

    try:
        with st.spinner("Reconociendo la operación..."):
            ocr_result = recognize_expression(processed)
    except OCRRecognitionError as exc:
        state["stage_error"] = ("del reconocimiento", str(exc))
        return
    state["ocr_result"] = ocr_result
    state["expression_input"] = ocr_result.expression


def _display_original(image_bytes: bytes) -> None:
    """Muestra la imagen suministrada por el usuario, si puede abrirse."""
    try:
        image = Image.open(io.BytesIO(image_bytes))
    except Exception:  # noqa: BLE001 - solo afecta a la vista previa.
        st.caption("No fue posible mostrar la imagen original.")
        return
    st.image(image, caption="Imagen original", width=640)


def _resolve_confirmed_expression() -> None:
    """Resuelve únicamente el texto confirmado por el usuario."""
    state = st.session_state
    confirmed = state.get("expression_input", "")
    if not confirmed.strip():
        state["solver_result"] = None
        state["solver_error"] = (
            "Escribe o confirma una expresión antes de resolverla."
        )
        return
    try:
        state["solver_result"] = solve_expression(confirmed)
    except MathSolverError as exc:
        state["solver_result"] = None
        state["solver_error"] = str(exc)
    except Exception:  # noqa: BLE001 - no se exponen trazas al usuario.
        state["solver_result"] = None
        state["solver_error"] = (
            "Ocurrió un error inesperado al resolver la expresión."
        )
    else:
        state["solver_error"] = None


def main() -> None:
    """Muestra la interfaz completa de MathVision."""
    st.set_page_config(page_title="Solucionador", layout="centered")
    st.title("Solucionador matemático mediante visión artificial")
    st.write(
        "Sube una imagen con una operación matemática. La aplicación la "
        "preprocesará, reconocerá la expresión y la resolverá después de "
        "que la revises."
    )
    st.info(
        "Alcance de esta versión: sumas, restas, multiplicaciones, "
        "divisiones, paréntesis, potencias y raíces cuadradas (sqrt), en "
        "una imagen clara con una sola operación. **Revisa siempre la "
        "expresión detectada antes de resolverla.**"
    )

    uploaded = st.file_uploader(
        "Imagen con la operación matemática",
        type=["png", "jpg", "jpeg"],
    )
    if uploaded is None:
        st.write("Sube una imagen para comenzar.")
        return

    image_bytes = uploaded.getvalue()
    _ensure_processed(_image_key(image_bytes, uploaded.name), image_bytes)
    state = st.session_state

    _display_original(image_bytes)

    processed = state.get("processed_image")
    if processed is not None:
        with st.expander("Imagen procesada (la que analiza el OCR)"):
            st.image(processed, caption="Imagen procesada", width=640)

    stage_error = state.get("stage_error")
    if stage_error is not None:
        stage, message = stage_error
        st.error(f"Error {stage}: {message}")
        return

    ocr_result = state.get("ocr_result")
    if ocr_result is None:
        return

    if ocr_result.confidence is not None:
        st.caption(f"Confianza OCR: {ocr_result.confidence:.0%}")
    if not ocr_result.expression:
        st.warning(
            "No se detectó texto en la imagen. Puedes escribir la "
            "expresión manualmente."
        )

    st.text_input(
        "Expresión detectada (revísala y corrígela si hace falta)",
        key="expression_input",
        on_change=_clear_solver_output,
        placeholder="Ej.: 12+7, (2+3)*4, sqrt(9)",
    )

    if st.button("Resolver", type="primary"):
        _resolve_confirmed_expression()

    solver_result = state.get("solver_result")
    if solver_result is not None:
        st.success(f"Resultado: {solver_result.result_text}")
        st.write(f"**Expresión interpretada:** `{solver_result.expression}`")

    solver_error = state.get("solver_error")
    if solver_error is not None:
        st.error(solver_error)


if __name__ == "__main__":
    main()

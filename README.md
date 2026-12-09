# MathVision

Aplicación web (prototipo académico) que recibe una imagen con una operación
matemática, reconoce sus caracteres mediante OCR, permite revisar la expresión
detectada y calcula su resultado con SymPy.

## Alcance de la primera versión

- Sumas, restas, multiplicaciones y divisiones.
- Paréntesis y jerarquía de operaciones.
- Potencias.
- Raíces cuadradas, cuando puedan representarse de forma compatible con el
  flujo de reconocimiento.

Se priorizan imágenes claras, con buena iluminación y una sola operación
claramente visible. El detalle completo está en `docs/DOCUMENT.md` y las
reglas de desarrollo en `AGENTS.md`.

## Estructura

| Archivo | Responsabilidad |
| --- | --- |
| `app.py` | Interfaz Streamlit y coordinación del flujo. |
| `image_processor.py` | Validación y preprocesamiento de imágenes (OpenCV). |
| `ocr_engine.py` | Reconocimiento OCR con EasyOCR y normalización de símbolos. |
| `math_solver.py` | Validación segura y resolución con SymPy. |
| `tests/` | Pruebas automatizadas por módulo. |
| `test_images/` | Imágenes de prueba autorizadas. |

Estado: Fase 1 (estructura inicial y entorno reproducible), Fase 2
(`image_processor.py`: validación, grises, reducción de ruido y contraste),
Fase 3 (`ocr_engine.py`: reconocimiento EasyOCR con confianza y
normalización de símbolos) y Fase 4 (`math_solver.py`: validación con lista
permitida y resolución segura con SymPy) completadas. Falta la interfaz
(`app.py`, Fase 5).

## Requisitos

- Linux
- Python 3.12
- [`uv`](https://docs.astral.sh/uv/) (para crear el entorno con Python 3.12)

## Instalación

```bash
uv venv --python 3.12 .venv --seed
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Las dependencias directas están fijadas a las versiones verificadas en
`requirements.txt`. PyTorch se instala en su variante CPU-only (el prototipo
no requiere GPU), por lo que el archivo incluye el índice oficial de PyTorch.

Verificación rápida de la instalación:

```bash
python -c "import cv2, easyocr, sympy, streamlit; print('OK')"
```

## Ejecución

```bash
streamlit run app.py
```

> Nota: `app.py` aún no contiene la interfaz; se implementará en la Fase 5.
> El comando está verificado: Streamlit arranca y sirve la aplicación.

"""Validación y resolución segura de expresiones matemáticas con SymPy.

Recibe una expresión reconocida por OCR o corregida manualmente por el
usuario, la normaliza, la valida contra una lista permitida y calcula su
resultado. El texto de entrada se trata como entrada no confiable: nunca
se ejecuta como código Python (sin ``eval``/``exec``) y el análisis se
hace con diccionarios mínimos más una validación posterior del resultado.

Este módulo no depende de Streamlit ni de componentes visuales.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import sympy
from sympy.parsing.sympy_parser import (
    convert_xor,
    parse_expr,
    standard_transformations,
)

_MAX_EXPRESSION_LENGTH = 200
_MAX_ABS_EXPONENT = 1000

_SYMBOL_REPLACEMENTS = str.maketrans(
    {
        "×": "*",
        "·": "*",
        "÷": "/",
        "−": "-",
        "–": "-",
    }
)
_COMMA_BETWEEN_DIGITS = re.compile(r"(?<=\d),(?=\d)")
_EXPONENT_LITERAL = re.compile(r"(?:\*\*|\^)\s*\(?\s*(-?\d+(?:\.\d+)?)")
_ALLOWED_CHARS = re.compile(r"^[0-9.+\-*/()^]+$")

_PARSE_LOCALS = {"sqrt": sympy.sqrt}
_PARSE_GLOBALS = {
    "Integer": sympy.Integer,
    "Float": sympy.Float,
    "Rational": sympy.Rational,
}
_PARSE_TRANSFORMATIONS = standard_transformations + (convert_xor,)
_ALLOWED_NODE_TYPES = (sympy.Number, sympy.Add, sympy.Mul, sympy.Pow)


class MathSolverError(ValueError):
    """Error base del solucionador matemático."""


class InvalidExpressionError(MathSolverError):
    """La expresión está vacía, es inválida o usa elementos no permitidos."""


class CalculationError(MathSolverError):
    """La expresión es válida pero no produce un número real finito."""


@dataclass(frozen=True)
class SolverResult:
    """Resultado de resolver una expresión matemática.

    Attributes:
        expression: Expresión normalizada que fue validada y resuelta.
        result_text: Texto del resultado, listo para mostrar al usuario.
        value: Valor simbólico ya validado (número real finito).
    """

    expression: str
    result_text: str
    value: sympy.Basic


def _normalize_expression(expression: str) -> str:
    """Aplica solo las normalizaciones contempladas para la primera versión."""
    compact = "".join(expression.split())
    if not compact:
        raise InvalidExpressionError("La expresión está vacía.")
    if len(compact) > _MAX_EXPRESSION_LENGTH:
        raise InvalidExpressionError(
            "La expresión supera la longitud máxima permitida "
            f"({_MAX_EXPRESSION_LENGTH} caracteres)."
        )
    compact = _COMMA_BETWEEN_DIGITS.sub(".", compact)
    compact = compact.translate(_SYMBOL_REPLACEMENTS)
    compact = compact.replace("√(", "sqrt(")
    return compact


def _validate_allowed_characters(normalized: str) -> None:
    """Rechaza cualquier carácter fuera de la lista permitida."""
    remainder = normalized.replace("sqrt", "")
    if not _ALLOWED_CHARS.match(remainder):
        raise InvalidExpressionError(
            "La expresión contiene caracteres no permitidos. Usa solo "
            "dígitos, +, -, *, /, paréntesis, ^ y sqrt."
        )


def _validate_exponent(normalized: str) -> None:
    """Rechaza exponentes literales abusivos antes de evaluarlos."""
    match = _EXPONENT_LITERAL.search(normalized)
    if match and abs(float(match.group(1))) > _MAX_ABS_EXPONENT:
        raise InvalidExpressionError("El exponente es demasiado grande.")


def _parse_expression(normalized: str) -> sympy.Basic:
    """Analiza la expresión con diccionarios mínimos, sin ejecutar código."""
    try:
        return parse_expr(
            normalized,
            local_dict=_PARSE_LOCALS,
            global_dict=_PARSE_GLOBALS,
            transformations=_PARSE_TRANSFORMATIONS,
            evaluate=True,
        )
    except MathSolverError:
        raise
    except Exception as exc:
        raise InvalidExpressionError(
            "La expresión no es válida: revisa los números, operadores "
            "y paréntesis."
        ) from exc


def _validate_result(value: sympy.Basic) -> None:
    """Comprueba que el resultado sea un número real finito y soportado."""
    if not isinstance(value, sympy.Basic):
        raise CalculationError("El resultado no es un número válido.")
    if getattr(value, "free_symbols", set()):
        raise CalculationError(
            "La expresión contiene símbolos que no están permitidos."
        )
    if not (value.is_number and value.is_real and value.is_finite):
        raise CalculationError(
            "El resultado no es un número real finito "
            "(por ejemplo, en una división entre cero)."
        )
    for node in sympy.preorder_traversal(value):
        if not isinstance(node, _ALLOWED_NODE_TYPES):
            raise CalculationError(
                "La expresión utiliza operaciones no soportadas."
            )


def _format_result(value: sympy.Basic) -> str:
    """Formatea el resultado: exacto si es entero/racional, decimal si es float."""
    if isinstance(value, sympy.Float):
        return format(float(value), ".10g")
    return str(value)


def solve_expression(expression: str) -> SolverResult:
    """Valida y resuelve una expresión matemática de la primera versión.

    Acepta sumas, restas, multiplicaciones, divisiones, paréntesis,
    potencias (``**`` o ``^``) y raíces cuadradas con ``sqrt(...)`` o
    ``√(...)``. La multiplicación debe ser explícita (``*``).

    Args:
        expression: Texto reconocido por OCR o corregido por el usuario.

    Returns:
        ``SolverResult`` con la expresión normalizada, el texto del
        resultado y el valor validado.

    Raises:
        TypeError: Si ``expression`` no es una cadena de texto.
        InvalidExpressionError: Si la expresión está vacía, supera el
            límite de longitud, contiene caracteres no permitidos o no
            puede analizarse.
        CalculationError: Si el resultado no es un número real finito o
            usa operaciones no soportadas.
    """
    if not isinstance(expression, str):
        raise TypeError("Se esperaba una expresión de texto.")
    normalized = _normalize_expression(expression)
    _validate_allowed_characters(normalized)
    _validate_exponent(normalized)
    value = _parse_expression(normalized)
    _validate_result(value)
    return SolverResult(
        expression=normalized,
        result_text=_format_result(value),
        value=value,
    )

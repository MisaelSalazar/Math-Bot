"""Pruebas de math_solver.py: alcance válido, rechazos y seguridad."""

import pytest

from math_solver import (
    CalculationError,
    InvalidExpressionError,
    MathSolverError,
    solve_expression,
)


@pytest.mark.parametrize(
    "expression,expected_text",
    [
        ("2+3", "5"),
        ("8-3", "5"),
        ("6*4", "24"),
        ("8/4", "2"),
        ("9/3", "3"),
        ("10/4", "5/2"),
        ("1/3", "1/3"),
        ("(2+3)*4", "20"),
        ("2+3*4", "14"),
        ("2^3", "8"),
        ("2**3", "8"),
        ("sqrt(9)", "3"),
        ("sqrt(25)", "5"),
        ("sqrt(2)", "sqrt(2)"),
        ("√(9)", "3"),
        (" 2 + 3 ", "5"),
        ("3--4", "7"),
        ("2.5+1", "3.5"),
        ("2,5+1", "3.5"),
        ("0.1+0.2", "0.3"),
        ("3×4", "12"),
        ("8÷2", "4"),
        ("5−2", "3"),
        ("-4+1", "-3"),
    ],
)
def test_valid_expressions(expression: str, expected_text: str) -> None:
    result = solve_expression(expression)

    assert result.result_text == expected_text


def test_result_value_and_normalized_expression() -> None:
    result = solve_expression("2,5 + 1")

    assert result.expression == "2.5+1"
    assert result.result_text == "3.5"
    assert float(result.value) == pytest.approx(3.5)


def test_error_types_are_value_errors() -> None:
    assert issubclass(InvalidExpressionError, MathSolverError)
    assert issubclass(CalculationError, MathSolverError)
    assert issubclass(MathSolverError, ValueError)


@pytest.mark.parametrize(
    "expression",
    [
        "",
        "   ",
        "2+",
        "()+2",
        "x+1",
        "2=2",
        "sin(1)",
        "__import__('os').system('ls')",
        "abc",
        "2(3)",
        "(2)(3)",
        "2sqrt(9)",
        "√9",
        "sqrt 9",
        "2,5,5",
        "9**999999",
    ],
)
def test_invalid_expressions_are_rejected(expression: str) -> None:
    with pytest.raises(InvalidExpressionError):
        solve_expression(expression)


def test_too_long_expression_is_rejected() -> None:
    with pytest.raises(InvalidExpressionError, match="longitud"):
        solve_expression("1" * 201)


def test_disallowed_characters_message() -> None:
    with pytest.raises(InvalidExpressionError, match="no permitidos"):
        solve_expression("2=2")


def test_large_exponent_message() -> None:
    with pytest.raises(InvalidExpressionError, match="exponente"):
        solve_expression("9**999999")


@pytest.mark.parametrize(
    "expression",
    [
        "1/0",
        "0/0",
        "sqrt(-1)",
    ],
)
def test_non_finite_or_non_real_results_are_calculation_errors(
    expression: str,
) -> None:
    with pytest.raises(CalculationError, match="número real finito"):
        solve_expression(expression)


def test_non_string_input_raises_type_error() -> None:
    with pytest.raises(TypeError, match="expresión de texto"):
        solve_expression(123)  # type: ignore[arg-type]

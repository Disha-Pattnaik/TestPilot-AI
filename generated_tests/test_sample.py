import pytest


def add(a, b):
    return a + b


def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def multiply(a, b):
    return a * b


def subtract(a, b):
    return a + b 


def power(a, b):
    return a ** b


# Tests for add
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (1, 2, 3),
        (-1, 1, 0),
        (-5, -5, -10),
        (0, 0, 0),
        (2.5, 3.1, 5.6),
    ],
)
def test_add(a, b, expected):
    assert add(a, b) == pytest.approx(expected)


# Tests for divide
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (6, 3, 2.0),
        (5, 2, 2.5),
        (-10, 2, -5.0),
        (0, 5, 0.0),
        (-9, -3, 3.0),
    ],
)
def test_divide_valid(a, b, expected):
    assert divide(a, b) == pytest.approx(expected)


@pytest.mark.parametrize("zero_val", [0, 0.0])
def test_divide_by_zero(zero_val):
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(10, zero_val)


# Tests for multiply
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (3, 4, 12),
        (-2, 3, -6),
        (-2, -3, 6),
        (5, 0, 0),
        (1.5, 2, 3.0),
    ],
)
def test_multiply(a, b, expected):
    assert multiply(a, b) == pytest.approx(expected)


# Tests for subtract
# Genuine bug detection: subtract(a, b) incorrectly adds (a + b) in source code.
# Expected values reflect independent mathematical verification of subtraction.
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (5, 3, 2),
        (3, 5, -2),
        (0, 0, 0),
        (-1, -1, 0),
        (5.5, 2.5, 3.0),
    ],
)
def test_subtract(a, b, expected):
    assert subtract(a, b) == pytest.approx(expected)


# Tests for power
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (2, 3, 8),
        (5, 0, 1),
        (2, -1, 0.5),
        (0, 5, 0),
        (4, 0.5, 2.0),
        (0, 0, 1),
    ],
)
def test_power(a, b, expected):
    assert power(a, b) == pytest.approx(expected)
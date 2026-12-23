import pytest


def compute_total(price: float, quantity: int, discount_pct: float = 0.0) -> float:
    return round(price * quantity * (1 - discount_pct / 100), 2)


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (2, 3, 5),
        (0, 0, 0),
        (-1, 5, 4),
        (100, 250, 350),
    ],
    ids=["positive", "zeros", "negative_and_positive", "large_numbers"],
)
def test_when_a_and_b_then_sum_is_c(a: int, b: int, expected: int) -> None:
    assert a + b == expected


@pytest.mark.parametrize(
    ("price", "quantity", "discount_pct", "expected"),
    [
        (10.0, 2, 0.0, 20.0),
        (50.0, 3, 10.0, 135.0),
        (19.99, 1, 25.0, 14.99),
        (0.0, 5, 50.0, 0.0),
    ],
    ids=["no_discount", "ten_percent_off", "rounded_discount", "zero_price"],
)
def test_compute_total_scenarios(
    price: float,
    quantity: int,
    discount_pct: float,
    expected: float,
) -> None:
    assert compute_total(price, quantity, discount_pct) == expected

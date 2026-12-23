import pytest


def compute_total(price: float, quantity: int, discount_pct: float = 0.0) -> float:
    if price < 0:
        raise ValueError("price cannot be negative")
    if quantity < 0:
        raise ValueError("quantity cannot be negative")
    if not 0.0 <= discount_pct <= 100.0:
        raise ValueError("discount_pct must be between 0 and 100")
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
def test_compute_total_success_scenarios(
    price: float,
    quantity: int,
    discount_pct: float,
    expected: float,
) -> None:
    assert compute_total(price, quantity, discount_pct) == expected


@pytest.mark.parametrize(
    ("price", "quantity", "discount_pct", "expected_error"),
    [
        (-5.0, 1, 0.0, "price cannot be negative"),
        (10.0, -2, 0.0, "quantity cannot be negative"),
        (10.0, 1, -10.0, "discount_pct must be between 0 and 100"),
        (10.0, 1, 150.0, "discount_pct must be between 0 and 100"),
    ],
    ids=[
        "negative_price",
        "negative_quantity",
        "negative_discount",
        "discount_over_100",
    ],
)
def test_compute_total_failure_scenarios(
    price: float,
    quantity: int,
    discount_pct: float,
    expected_error: str,
) -> None:
    with pytest.raises(ValueError, match=expected_error):
        compute_total(price, quantity, discount_pct)

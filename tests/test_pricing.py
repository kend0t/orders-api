from decimal import Decimal

from app.models import OrderItem
from app.pricing import apply_discount, line_total, order_total, validate_discount_code


def item(unit_price: float, quantity: int = 1) -> OrderItem:
    return OrderItem(product_id="sku", quantity=quantity, unit_price=unit_price)


def test_line_total_rounds_half_up_to_the_cent() -> None:
    assert line_total(1, 1.005) == Decimal("1.01")
    assert line_total(3, 0.10) == Decimal("0.30")
    assert line_total(2, 9.99) == Decimal("19.98")


def test_order_total_sums_lines() -> None:
    assert order_total([item(9.99, 2), item(0.5)]) == 20.48
    assert order_total([item(0.1), item(0.2)]) == 0.3


def test_order_total_rounding() -> None:
    """Each line is rounded to the cent before the sum, as on an invoice.

    1.005 and 2.005 each round up to the next cent on their own line
    (1.01 + 2.01 = 3.02). Summing first and rounding once would give 3.01, a
    cent short of what the customer sees on the itemised receipt.
    """
    assert order_total([item(1.005), item(2.005)]) == 3.02


# ── Discount code tests ────────────────────────────────────────────────


def test_validate_discount_code_known_codes() -> None:
    assert validate_discount_code("SAVE10") == 10
    assert validate_discount_code("welcome20") == 20  # case-insensitive
    assert validate_discount_code("HaLfOfF") == 50


def test_validate_discount_code_unknown_returns_none() -> None:
    assert validate_discount_code("BOGUS") is None
    assert validate_discount_code("") is None


def test_apply_discount_rounds_correctly() -> None:
    subtotal = Decimal("20.48")
    assert apply_discount(subtotal, 10) == Decimal("18.43")  # 20.48 * 0.9 = 18.432 → 18.43
    assert apply_discount(subtotal, 50) == Decimal("10.24")


def test_order_total_with_valid_discount_code() -> None:
    # 9.99*2 + 0.50 = 20.48; SAVE10 → 20.48 * 0.9 = 18.43
    assert order_total([item(9.99, 2), item(0.5)], discount_code="SAVE10") == 18.43


def test_order_total_with_invalid_discount_code_is_ignored() -> None:
    assert order_total([item(9.99, 2), item(0.5)], discount_code="FAKE") == 20.48


def test_order_total_without_discount_code_unchanged() -> None:
    assert order_total([item(9.99, 2), item(0.5)], discount_code=None) == 20.48


"""Money math for orders.

Prices are floats at the API edge; every calculation here goes through
Decimal so half-cent values round the way an invoice does (half up), not the
way binary floats do. Each line is rounded to the cent before the lines are
summed, which is how the line items on a printed invoice add up.
"""

from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol

CENT = Decimal("0.01")

# ── Discount codes ──────────────────────────────────────────────────────
# Maps uppercase code → percentage off (0‑100).
DISCOUNT_CODES: dict[str, int] = {
    "SAVE10": 10,
    "WELCOME20": 20,
    "HALFOFF": 50,
}


def validate_discount_code(code: str) -> int | None:
    """Return the percentage discount for *code*, or ``None`` if invalid."""
    return DISCOUNT_CODES.get(code.upper())


def apply_discount(subtotal: Decimal, percentage: int) -> Decimal:
    """Reduce *subtotal* by *percentage* %, rounded to the cent."""
    factor = Decimal(100 - percentage) / Decimal(100)
    return (subtotal * factor).quantize(CENT, rounding=ROUND_HALF_UP)


# ── Line / order totals ────────────────────────────────────────────────


class Line(Protocol):
    quantity: int
    unit_price: float


def line_total(quantity: int, unit_price: float) -> Decimal:
    """One line, rounded to the cent."""
    amount = Decimal(str(unit_price)) * quantity
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def order_total(items: list[Line], discount_code: str | None = None) -> float:
    """Sum of the rounded line totals, as the float the API returns.

    If a valid *discount_code* is supplied the percentage discount is
    applied to the subtotal before the final rounding step.
    """
    subtotal = sum(
        (line_total(item.quantity, item.unit_price) for item in items),
        Decimal("0"),
    )
    if discount_code is not None:
        pct = validate_discount_code(discount_code)
        if pct is not None:
            subtotal = apply_discount(subtotal, pct)
    return float(subtotal.quantize(CENT, rounding=ROUND_HALF_UP))

from decimal import Decimal


def cents_to_brl(amount_cents: int) -> str:
    """
    Converts an amount in cents to a string representation in Brazilian Reais (BRL).

    Args:
        amount_cents: The amount in cents.

    Returns:
        The amount in BRL formatted as a string.
    """
    amount_brl = Decimal(amount_cents) / Decimal(100)
    sign = "-" if amount_brl < 0 else ""
    str_amount_brl = f"{abs(amount_brl):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sign}R$ {str_amount_brl}"

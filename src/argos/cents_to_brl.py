from decimal import Decimal


def cents_to_brl(amount_cents: int) -> str:
    """
    Converts an amount in cents to a string representation in Brazilian Reais (BRL).
    Args:
        amount_cents (int): The amount in cents.
    Returns:
        str: The amount in BRL formatted as a string.
    """
    amount_brl = Decimal(amount_cents) / Decimal(100)
    return f"R$ {amount_brl:.2f}"

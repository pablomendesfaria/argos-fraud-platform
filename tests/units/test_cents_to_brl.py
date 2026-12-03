import pytest

from argos.cents_to_brl import cents_to_brl


@pytest.mark.unit
def test_cents_to_brl():
    # Test cases
    test_cases = [
        (0, "R$ 0.00"),
        (1, "R$ 0.01"),
        (100, "R$ 1.00"),
        (12345, "R$ 123.45"),
        (999999, "R$ 9999.99"),
        (-100, "R$ -1.00"),
        (-12345, "R$ -123.45"),
    ]

    for amount_cents, expected in test_cases:
        assert cents_to_brl(amount_cents) == expected

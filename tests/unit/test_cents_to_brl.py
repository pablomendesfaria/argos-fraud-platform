import pytest

from argos.common.money import cents_to_brl


@pytest.mark.parametrize(
    "amount_cents, expected",
    [
        (0, "R$ 0,00"),
        (1, "R$ 0,01"),
        (100, "R$ 1,00"),
        (12345, "R$ 123,45"),
        (999999, "R$ 9.999,99"),
        (100000000, "R$ 1.000.000,00"),
        (-1, "-R$ 0,01"),
        (-100, "-R$ 1,00"),
        (-12345, "-R$ 123,45"),
    ],
)
def test_cents_to_brl(amount_cents: int, expected: str) -> None:
    assert cents_to_brl(amount_cents) == expected

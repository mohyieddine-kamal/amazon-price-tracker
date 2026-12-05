import pytest

from price import format_price, parse_price


@pytest.mark.parametrize(
    "text, expected",
    [
        ("19,49 €", 19.49),
        ("1 299,99 €", 1299.99),          # plain space as thousands separator
        ("1 299,99 €", 1299.99),  # non-breaking space
        ("1 299,99 €", 1299.99),      # narrow non-breaking space
        ("1.299,99 €", 1299.99),           # dot thousands, comma decimal
        ("8.11", 8.11),                    # plain dot decimal
        ("42 €", 42.0),
    ],
)
def test_parse_price(text, expected):
    assert parse_price(text) == pytest.approx(expected)


@pytest.mark.parametrize("bad", ["", "   ", "€", "N/A"])
def test_parse_price_rejects_garbage(bad):
    with pytest.raises(ValueError):
        parse_price(bad)


def test_format_price():
    assert format_price(19.49) == "19,49 €"
    assert format_price(1299.99) == "1 299,99 €"

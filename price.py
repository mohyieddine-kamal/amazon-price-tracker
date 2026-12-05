import re


def parse_price(text: str) -> float:
    """Turn an Amazon.fr price string into a float.

    Handles the currency symbol, thousands separators (plain, non-breaking
    and narrow non-breaking spaces) and both ',' and '.' as the decimal mark,
    so "19,49 €" and "1 299,99 €" both parse correctly.
    """
    cleaned = text.replace(" ", " ").replace(" ", " ")
    cleaned = cleaned.replace("€", "").replace("EUR", "").strip()
    cleaned = cleaned.replace(" ", "")  # spaces are thousands separators here

    if "," in cleaned and "." in cleaned:
        # The right-most separator is the decimal one
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")

    cleaned = re.sub(r"[^0-9.]", "", cleaned)
    if cleaned in ("", "."):
        raise ValueError(f"could not parse a price from {text!r}")
    return float(cleaned)


def format_price(value: float) -> str:
    """Format a float as a French price, e.g. 1299.99 -> '1 299,99 €'."""
    formatted = f"{value:,.2f}".replace(",", " ").replace(".", ",")
    return f"{formatted} €"

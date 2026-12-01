from decimal import Decimal, InvalidOperation


def clean_number(text):
    cleaned = text.replace(" ", "").replace(",", "")
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        raise ValueError(f"Not a valid number: {text!r}")
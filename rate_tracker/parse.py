import re
from decimal import Decimal, InvalidOperation


def clean_number(text):
    cleaned = text.replace(" ", "").replace(",", "")
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        raise ValueError(f"Not a valid number: {text!r}")

def is_data_row(row):
    return bool(row and re.fullmatch(r"[A-Z]{3}(?:/[A-Z]{3})?", (row[0] or "").strip()))

from decimal import Decimal


def clean_number(text):
    return Decimal(text.replace(" ", "").replace(",", ""))
import re
from datetime import datetime
from decimal import Decimal
from typing import NamedTuple

import pdfplumber


def clean_number(text):
    value = "".join((text or "").split())
    if not re.fullmatch(r"-?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:[.][0-9]+)?", value):
        raise ValueError(f"Not a valid number: {text!r}")
    return Decimal(value.replace(",", ""))


def is_data_row(row):
    return bool(row and re.fullmatch(r"[A-Z]{3}(?:/[A-Z]{3})?", (row[0] or "").strip()))


class Rate(NamedTuple):
    currency: str
    starred: bool
    bid: Decimal
    ask: Decimal
    mid: Decimal
    zwg_bid: Decimal
    zwg_ask: Decimal
    zwg_mid: Decimal


def parse_row(row):
    if not is_data_row(row) or len(row) != 8 or row[1] not in ("", None, "*"):
        raise ValueError(f"Unexpected rate row: {row}")
    return Rate(row[0].strip(), row[1] == "*", *map(clean_number, row[2:]))


def parse_table(rows):
    rates = []
    for row in rows:
        if is_data_row(row):
            rates.append(parse_row(row))
        elif row and any(re.search("[0-9]", cell or "") for cell in row[2:]):
            raise ValueError(f"Unrecognized currency: {row}")
    return rates


def extract_date(rows):
    label = rows[0][0].strip()
    for pattern in ("%A, %d %B %Y", "%A, %B %d, %Y"):
        try:
            return datetime.strptime(label, pattern).date()
        except ValueError:
            continue
    raise ValueError(f"Unknown bulletin date: {label}")


def parse_pdf(path, expected):
    with pdfplumber.open(path) as pdf:
        rows = pdf.pages[0].extract_table()
        if not rows or extract_date(rows) != expected:
            raise ValueError(f"Missing table or wrong publication date for {expected}")
        if rows[1] != ["CURRENCY", "INDICES", "BID", "ASK", "MID RATE",
                       "BID RATE", "ASK RATE", "MID RATE"]:
            raise ValueError("Unexpected table headings")
        return parse_table(rows)

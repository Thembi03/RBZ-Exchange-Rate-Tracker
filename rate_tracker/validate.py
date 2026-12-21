from decimal import Decimal


def validate(rates, adjacent=()):
    codes = {r.currency for r in rates}
    if "USD" not in codes or len(codes) != len(rates):
        raise ValueError("Missing USD or duplicate currency")
    for r in rates:
        if any(not x.is_finite() or x <= 0 for x in r[2:]):
            raise ValueError(f"Invalid value for {r.currency}")
        if not (r.bid <= r.mid <= r.ask and r.zwg_bid <= r.zwg_mid <= r.zwg_ask):
            raise ValueError(f"Inconsistent spread for {r.currency}")
    for before, after in adjacent:
        for code in before.keys() & after.keys():
            if any(abs(b / a - 1) > Decimal("0.25")
                   for a, b in zip(before[code], after[code])):
                raise ValueError(f"Review change over 25% for {code}")

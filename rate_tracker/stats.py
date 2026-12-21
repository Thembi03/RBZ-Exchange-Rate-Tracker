from decimal import Decimal
from statistics import mean, pstdev


def summary(rows):
    values = [Decimal(row["zwg_mid"]) for row in rows[-8:]]
    changes = [(b / a - 1) * 100 for a, b in zip(values, values[1:])]
    return {
        "change_pct": str(round(changes[-1], 4)) if changes else None,
        "mean_7": str(round(mean(values[-7:]), 5)) if len(values) >= 7 else None,
        "volatility_7_pct": str(round(pstdev(changes), 4)) if len(changes) == 7 else None,
    }

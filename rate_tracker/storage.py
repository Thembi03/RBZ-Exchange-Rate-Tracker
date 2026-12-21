import sqlite3
from contextlib import closing
from decimal import Decimal
from pathlib import Path

from .validate import validate

DB = Path("data/history.sqlite")


def connect(path):
    path.parent.mkdir(exist_ok=True, parents=True)
    db = sqlite3.connect(path, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS rates (
        day TEXT, currency TEXT, starred INTEGER, bid TEXT, ask TEXT, mid TEXT,
        zwg_bid TEXT, zwg_ask TEXT, zwg_mid TEXT, PRIMARY KEY(day, currency))""")
    return db


def save(day, rates, path=DB):
    day = day.isoformat()
    with closing(connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        current = {r.currency: r[2:] for r in rates}
        adjacent = []
        for op, agg in [("<", "max"), (">", "min")]:
            rows = db.execute(f"SELECT * FROM rates WHERE day = "
                              f"(SELECT {agg}(day) FROM rates WHERE day {op} ?)", (day,))
            other = {r["currency"]: tuple(map(Decimal, r[3:])) for r in rows}
            adjacent.append((other, current) if op == "<" else (current, other))
        validate(rates, adjacent)
        db.execute("DELETE FROM rates WHERE day = ?", (day,))
        db.executemany("INSERT INTO rates VALUES (?,?,?,?,?,?,?,?,?)",
                       [(day, r.currency, r.starred, *map(str, r[2:])) for r in rates])


def history(currency=None, path=DB):
    with closing(connect(path)) as db:
        query = "SELECT * FROM rates WHERE "
        if currency:
            rows = db.execute(query + "currency = ? ORDER BY day", (currency,))
        else:
            rows = db.execute(query + "day = (SELECT max(day) FROM rates) ORDER BY currency")
        return [dict(row, starred=bool(row["starred"])) for row in rows]

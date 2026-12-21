from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

ROOT = "https://www.rbz.co.zw/documents/Exchange_Rates"


def build_url(d: date, padded=False):
    month = d.strftime("%B")
    day = f"{d.day:02}" if padded else str(d.day)
    return f"{ROOT}/{d.year}/{month}/RATES_{day}_{month.upper()}_{d.year}.pdf"


def fetch(day, directory=Path("data/raw")):
    path = directory / f"{day}.pdf"
    if path.exists():
        return path
    for padded in ([False, True] if day.day < 10 else [False]):
        response = requests.get(build_url(day, padded), timeout=30,
                                headers={"User-Agent": "rate-tracker/0.1 (learning project)"})
        if response.status_code == 404:
            continue
        response.raise_for_status()
        if not response.content.startswith(b"%PDF-"):
            raise ValueError(f"Expected PDF for {day}")
        directory.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=directory, delete=False) as tmp:
            tmp.write(response.content)
        Path(tmp.name).replace(path)
        return path
    return None

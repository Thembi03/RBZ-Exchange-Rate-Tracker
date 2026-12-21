import argparse
from datetime import date, datetime, timedelta, timezone
from time import sleep

from .fetch import fetch
from .parse import parse_pdf
from .storage import save


def main():
    parser = argparse.ArgumentParser()
    today = datetime.now(timezone(timedelta(hours=2))).date()
    parser.add_argument("start", type=date.fromisoformat, nargs="?", default=today)
    parser.add_argument("end", type=date.fromisoformat, nargs="?")
    args = parser.parse_args()
    day, end = args.start, args.end or args.start
    if day > end:
        parser.error("Start must be on or before end")
    while day <= end:
        path = fetch(day)
        if path:
            rates = parse_pdf(path, day)
            save(day, rates)
            print(day, len(rates), "quotes")
        else:
            print(day, "No publication")
        day += timedelta(days=1)
        if day <= end:
            sleep(1)


if __name__ == "__main__":
    main()

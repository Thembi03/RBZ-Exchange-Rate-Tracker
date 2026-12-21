"""Run once at startup and at 18:00 Harare time each day."""
import logging
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

ZONE = timezone(timedelta(hours=2))


def main():
    while True:
        day = datetime.now(ZONE).date()
        result = subprocess.run([sys.executable, "-m", "rate_tracker.ingest",
                                 str(day - timedelta(days=3)), str(day)])
        if result.returncode:
            logging.error("Ingestion failed. Retrying in an hour.")
            time.sleep(3600)
            continue
        now = datetime.now(ZONE)
        target = now.replace(hour=18, minute=0, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        time.sleep((target - now).total_seconds())


if __name__ == "__main__":
    main()

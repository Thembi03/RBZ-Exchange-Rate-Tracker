# RBZ Exchange Rate Tracker

**In development** · [CI](https://github.com/Thembi03/RBZ-Exchange-Rate-Tracker/actions)

Explore official Reserve Bank of Zimbabwe interbank bulletins by publication date and currency.
This independent project excludes parallel-market rates. It preserves both bid/ask/mid blocks,
paired codes, retired currencies and the original indices marker. Quote directions vary, so this
is a bulletin archive, not a currency converter.

## Windows quick start

From the repository root in cmd, create the environment once with `py -3.14 -m venv .venv`.
Activate it in every new terminal.

```bat
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pytest -v
python -m rate_tracker.ingest 2026-11-30 2026-12-21
python -m streamlit run dashboard.py
```

Open [the dashboard](http://localhost:8501). In a second activated terminal run
`python -m uvicorn rate_tracker.api:app`. Visit [interactive docs](http://localhost:8000/docs),
[/rates](http://localhost:8000/rates) for the latest snapshot or
[/rates?currency=ZMW%2FZMK](http://localhost:8000/rates?currency=ZMW%2FZMK) for a series.
Decimal values are returned as strings. Results can be cached for five minutes.

## Imports and checks

Run `python -m rate_tracker.ingest` for today in Harare, or pass one date or an inclusive range.
`python -m rate_tracker.schedule` runs at startup and 18:00 Harare time, revisiting four days.
Keep the process running. Missing PDFs (404) are skipped. Other errors stop an import and
the scheduler retries in an hour. Inspect failures before accepting unusual moves.

The importer archives [RBZ](https://www.rbz.co.zw/) PDFs in `data/raw/YYYY-MM-DD.pdf` and
reuses them on rerun. Check the cached file before moving it aside to retrieve a correction.
The first table must match the expected headings and date. Nonpositive quotes, missing USD,
duplicate codes, inverted spreads and changes over 25% in any quote versus an adjacent stored
publication reject the snapshot. The threshold is a project heuristic. SQLite replaces each
day atomically in `data/history.sqlite`. Back up the data directory with writers stopped.

The dashboard uses the published ZWG mid. Change compares consecutive observations, the mean
covers seven publications, and volatility is the population standard deviation of seven percentage
changes. Missing days are never interpolated.

## Containers and deployment

Run `docker compose up --build -d` for the dashboard, API and daily job, sharing the host data
directory. Use `docker compose logs scheduler` to check imports and `docker compose down` to stop.
Ports bind to localhost. For a historical import use
`docker compose run --rm scheduler python -m rate_tracker.ingest 2026-11-30 2026-12-21`.

AWS deployment is pending. Target Cape Town (af-south-1). Verify account Free Tier eligibility,
regional availability and all compute, storage, network and public endpoint costs before provisioning.
The local stack needs persistent storage and a single writer. Keep SQLite and raw files private.

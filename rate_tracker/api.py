from fastapi import FastAPI, HTTPException, Response

from .stats import summary
from .storage import history

app = FastAPI(title="RBZ interbank bulletin archive")


@app.get("/rates")
def rates(response: Response, currency: str | None = None):
    rows = history(currency.upper() if currency else None)
    if not rows:
        raise HTTPException(404, "No published rates found")
    response.headers["Cache-Control"] = "public, max-age=300"
    return {"quotes": rows, "zwg_mid_stats": summary(rows) if currency else None}

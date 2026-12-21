from datetime import date

import streamlit as st

from rate_tracker.fetch import build_url
from rate_tracker.stats import summary
from rate_tracker.storage import history

st.set_page_config(page_title="RBZ | Interbank rates", layout="wide")
st.caption("ZIMBABWE   /   RESERVE BANK BULLETINS")
st.title("Interbank exchange rates")
st.write("Official RBZ interbank quotes. Parallel-market rates are excluded.")


@st.cache_data(ttl=300)
def load(currency=None):
    return history(currency)


latest = load()
if not latest:
    st.info("No bulletins available yet. Run python -m rate_tracker.ingest to import rates.")
    st.stop()

day = latest[0]["day"]
st.caption(f"Latest stored publication Â· {day}   /   {len(latest)} currencies")
codes = [row["currency"] for row in latest]
code = st.selectbox("Currency", codes, index=codes.index("USD"))
rows = load(code)
stats = summary(rows)
a, b, c = st.columns(3)
change = stats["change_pct"]
a.metric("Published ZWG mid", rows[-1]["zwg_mid"], change + "%" if change else None)
b.metric("7-publication mean", stats["mean_7"] or "â€”")
vol = stats["volatility_7_pct"]
c.metric("7-change volatility", vol + "%" if vol else "â€”")
st.caption("Change is from the previous stored publication. Volatility uses the population "
           "standard deviation of seven percentage changes. A dash means insufficient history.")
if len(rows) > 1:
    st.vega_lite_chart({
        "data": {"values": rows},
        "height": 260,
        "mark": {"type": "line", "point": True, "color": "#09796B"},
        "encoding": {
            "x": {"field": "day", "type": "temporal", "title": "Publication"},
            "y": {"field": "zwg_mid", "type": "quantitative", "title": "ZWG mid",
                  "scale": {"zero": False}},
            "tooltip": [{"field": "day"}, {"field": "zwg_mid"}],
        },
    }, width="stretch")
st.subheader(f"All quotes Â· {day}")
st.caption("Starred indicates an asterisk in the RBZ indices column. Both blocks retain "
           "their published direction. No conversion or inversion is applied.")
st.dataframe(latest, hide_index=True, width="stretch")
st.link_button("RBZ bulletin", build_url(date.fromisoformat(day)))

"""AURUM Signal Desk - main Streamlit app."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import (APP_NAME, APP_TAGLINE, EXPIRY_TEXT, HISTORY_LIMIT, PAIRS,
                    PLATFORMS, STALE_MINUTES, TIMEFRAMES, TIMEZONES)
from core.data import clear_cache, get_candles
from core.indicators import add_indicators
from core.signal_engine import analyze
from ui.styles import disclaimer, header, inject_css, signal_card

st.set_page_config(page_title=APP_NAME, page_icon="💎", layout="wide")
inject_css()
header(APP_NAME, APP_TAGLINE)

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown("### Settings")
    platform = st.selectbox("Platform", PLATFORMS)
    pair_name = st.selectbox("Market / Pair", list(PAIRS.keys()))
    tf_name = st.selectbox("Timeframe / Expiry", list(TIMEFRAMES.keys()))
    tz = st.selectbox("Timezone", TIMEZONES, index=1)
    demo = st.checkbox("Demo data (sirf testing, fake prices)", value=False)
    st.caption(
        "Data Yahoo Finance se aata hai (thora delay ho sakta hai). "
        "Broker ke OTC pairs available nahi hain."
    )

symbol = PAIRS[pair_name]
interval = TIMEFRAMES[tf_name]

if "history" not in st.session_state:
    st.session_state["history"] = []

# ---------------- Generate ----------------
if st.button("Generate Signal"):
    with st.spinner("Market scan ho raha hai..."):
        clear_cache()
        df, err = get_candles(symbol, interval, demo)
        if err:
            st.session_state.pop("result", None)
            st.error(err)
        else:
            dfi = add_indicators(df).dropna()
            if len(dfi) < 5:
                st.session_state.pop("result", None)
                st.error("Indicators ke liye data kam hai. Dobara try karein.")
            else:
                res = analyze(dfi)
                last_ts = dfi.index[-1]
                st.session_state["result"] = {
                    "res": res, "df": dfi, "pair": pair_name,
                    "platform": platform, "tf": interval, "demo": demo,
                    "last_ts": last_ts,
                }
                shown = last_ts.tz_convert(tz).strftime("%H:%M")
                st.session_state["history"].insert(0, {
                    "Time": pd.Timestamp.now(tz=tz).strftime("%d %b %H:%M:%S"),
                    "Platform": platform, "Pair": pair_name,
                    "Expiry": EXPIRY_TEXT[interval],
                    "Signal": res.direction, "Strength %": res.strength,
                    "Candle": shown,
                })
                del st.session_state["history"][HISTORY_LIMIT:]

# ---------------- Result ----------------
data = st.session_state.get("result")
if data:
    res, dfi = data["res"], data["df"]
    last_ts = data["last_ts"]
    when = last_ts.tz_convert(tz).strftime("%H:%M")

    if data["demo"]:
        st.warning("DEMO MODE: ye fake random data hai, trade ke liye use na karein.")
    else:
        age = (pd.Timestamp.now(tz="UTC") - last_ts).total_seconds() / 60
        if age > STALE_MINUTES:
            st.warning(
                f"Last candle {int(age)} minute purani hai - market band ho sakta hai. "
                "Is signal par trade na karein."
            )

    signal_card(res.direction, res.strength, data["pair"], data["platform"],
                EXPIRY_TEXT[data["tf"]], res.price, when, res.agree, res.total)

    tab_chart, tab_why, tab_hist = st.tabs(["Chart", "Why this signal", "History"])

    with tab_chart:
        d = dfi.tail(80)
        x = d.index.tz_convert(tz).strftime("%d %b %H:%M")
        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=x, open=d["Open"], high=d["High"], low=d["Low"], close=d["Close"],
            increasing_line_color="#2ECC71", decreasing_line_color="#E74C3C",
            name="Price"))
        fig.add_trace(go.Scatter(x=x, y=d["ema9"], name="EMA 9",
                                 line=dict(color="#D4AF37", width=1.5)))
        fig.add_trace(go.Scatter(x=x, y=d["ema21"], name="EMA 21",
                                 line=dict(color="#8E9AAF", width=1.5)))
        fig.add_trace(go.Scatter(x=x, y=d["bb_up"], name="BB Upper",
                                 line=dict(color="#5b5640", width=1, dash="dot")))
        fig.add_trace(go.Scatter(x=x, y=d["bb_low"], name="BB Lower",
                                 line=dict(color="#5b5640", width=1, dash="dot")))
        fig.update_layout(
            template="plotly_dark", height=480,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis_rangeslider_visible=False,
            legend=dict(orientation="h", y=1.04),
        )
        fig.update_xaxes(type="category", nticks=8, showgrid=False)
        fig.update_yaxes(gridcolor="#1c1a12")
        st.plotly_chart(fig)

    with tab_why:
        rows = [{"Indicator": v.name, "Reading": v.reading, "Leaning": v.label}
                for v in res.votes]
        st.dataframe(pd.DataFrame(rows), hide_index=True)
        st.caption(
            f"Combined score: {res.score:+.3f}. Strength indicators ke agreement ko "
            "dikhata hai - ye jeetne ki probability nahi hai."
        )

    with tab_hist:
        st.dataframe(pd.DataFrame(st.session_state["history"]), hide_index=True)
else:
    st.info("Left sidebar me market chunein, phir **Generate Signal** dabayein.")

disclaimer()

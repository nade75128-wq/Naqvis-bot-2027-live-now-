"""Turns indicator readings into a CALL / PUT / NO TRADE decision."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from config import SIGNAL_THRESHOLD


@dataclass
class Vote:
    name: str
    reading: str
    lean: float      # -1 (PUT) .. +1 (CALL)
    weight: float

    @property
    def label(self) -> str:
        if self.lean > 0.15:
            return "CALL"
        if self.lean < -0.15:
            return "PUT"
        return "Neutral"


@dataclass
class Result:
    direction: str            # CALL / PUT / NO TRADE
    strength: int             # 0..100 (indicator agreement, NOT win probability)
    score: float
    price: float
    votes: list = field(default_factory=list)
    agree: int = 0
    total: int = 0


def _f(x) -> float:
    return float(x)


def analyze(df: pd.DataFrame) -> Result:
    last, prev = df.iloc[-1], df.iloc[-2]
    price = _f(last["Close"])
    votes: list[Vote] = []

    # 1) Trend: EMA 9 vs 21
    gap = (_f(last["ema9"]) - _f(last["ema21"])) / price
    lean = max(-1.0, min(1.0, gap / 0.0004))
    votes.append(Vote("EMA 9/21 Trend",
                      "EMA9 above EMA21" if gap > 0 else "EMA9 below EMA21",
                      lean, 2.0))

    # 2) Bigger trend: price vs EMA 50
    diff50 = price - _f(last["ema50"])
    votes.append(Vote("Price vs EMA 50",
                      "Above EMA50" if diff50 > 0 else
                      ("Below EMA50" if diff50 < 0 else "On EMA50"),
                      0.8 * float(np.sign(diff50)), 1.0))

    # 3) MACD histogram + slope
    h, hp = _f(last["macd_hist"]), _f(prev["macd_hist"])
    lean = 0.7 * float(np.sign(h)) + 0.3 * float(np.sign(h - hp))
    votes.append(Vote("MACD",
                      f"Hist {'positive' if h > 0 else 'negative'}, "
                      f"{'rising' if h > hp else 'falling'}",
                      lean, 1.5))

    # 4) RSI
    r = _f(last["rsi"])
    if r < 30:
        lean, txt = 1.0, f"RSI {r:.1f} oversold"
    elif r > 70:
        lean, txt = -1.0, f"RSI {r:.1f} overbought"
    else:
        lean, txt = (r - 50) / 50, f"RSI {r:.1f} (normal zone)"
    votes.append(Vote("RSI 14", txt, lean, 1.5))

    # 5) Bollinger Bands
    if price < _f(last["bb_low"]):
        lean, txt = 1.0, "Price below lower band"
    elif price > _f(last["bb_up"]):
        lean, txt = -1.0, "Price above upper band"
    else:
        lean, txt = 0.0, "Inside bands"
    votes.append(Vote("Bollinger Bands", txt, lean, 1.0))

    # 6) Stochastic
    k, d = _f(last["stoch_k"]), _f(last["stoch_d"])
    if k < 20 and k > d:
        lean, txt = 1.0, f"%K {k:.0f} oversold, turning up"
    elif k > 80 and k < d:
        lean, txt = -1.0, f"%K {k:.0f} overbought, turning down"
    else:
        lean, txt = 0.0, f"%K {k:.0f} / %D {d:.0f}"
    votes.append(Vote("Stochastic", txt, lean, 1.0))

    # Flat market guard: no movement => nothing to trade
    if _f(last["atr"]) / price < 1e-6:
        return Result("NO TRADE", 0, 0.0, price, votes, 0, len(votes))

    # 7) Short-term candle momentum (last 3 closes)
    c = df["Close"].iloc[-4:]
    ups = int((c.diff().dropna() > 0).sum())
    lean = (ups - 1.5) / 1.5
    votes.append(Vote("Candle Momentum", f"{ups}/3 recent candles up", lean, 0.5))

    total_w = sum(v.weight for v in votes)
    score = sum(v.lean * v.weight for v in votes) / total_w

    if score >= SIGNAL_THRESHOLD:
        direction = "CALL"
    elif score <= -SIGNAL_THRESHOLD:
        direction = "PUT"
    else:
        direction = "NO TRADE"

    strength = int(round(min(1.0, abs(score) / 0.6) * 100))
    if direction == "CALL":
        agree = sum(1 for v in votes if v.lean > 0.15)
    elif direction == "PUT":
        agree = sum(1 for v in votes if v.lean < -0.15)
    else:
        agree = sum(1 for v in votes if abs(v.lean) <= 0.15)

    return Result(direction, strength, round(score, 3), price,
                  votes, agree, len(votes))

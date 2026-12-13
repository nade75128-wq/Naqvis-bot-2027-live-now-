# AURUM Signal Desk

Luxury dark-gold Streamlit app. **Generate Signal** dabate hi bot live market candles
analyse karta hai aur **CALL / PUT / NO TRADE** batata hai (EMA, MACD, RSI, Bollinger,
Stochastic, momentum ka weighted combination).

> Educational tool. Profit ki guarantee nahi. Binary options high-risk hain; pehle
> demo account par test karein. Quotex / Pocket Option se affiliated nahi.
> Ye bot trade khud place nahi karta - sirf signal deta hai.

## Files

| File | Kaam |
|---|---|
| `app.py` | Main Streamlit app (UI + flow) |
| `config.py` | Pairs, timeframes, thresholds |
| `core/data.py` | Market data (Yahoo Finance) + demo data |
| `core/indicators.py` | Indicators (pure pandas, koi extra library nahi) |
| `core/signal_engine.py` | CALL/PUT decision logic |
| `ui/styles.py` | Luxury CSS + signal card |
| `.streamlit/config.toml` | Dark/gold theme |
| `requirements.txt` | Dependencies |

## Local run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## GitHub + Streamlit Cloud deploy

1. Zip **extract** karein. Andar ke files (`app.py`, `requirements.txt`, `core/`, `ui/`, ...)
   GitHub repo ke **root** me hone chahiye - folder ke andar folder nahi.
2. GitHub par new repo banayein, saari files upload karein (`.streamlit` folder bhi).
3. share.streamlit.io -> **New app** -> repo select -> Main file path: `app.py` -> Deploy.

## Common errors

- **ModuleNotFoundError: core / ui / config** - files repo root me nahi hain
  (extra folder ke andar chali gayi). `app.py` aur `core/` same level par hon.
- **File does not exist: app.py** - Main file path galat hai.
- **Live data nahi mila** - weekend par forex band hota hai. BTC-USD / ETH-USD try karein.
- **Rate limit (Yahoo)** - 30-60 second ruk kar dobara dabayein.

## Limitations

- Data Yahoo Finance se hai; broker ki price/OTC pairs se thora farq ho sakta hai.
- Quotex/Pocket Option ki official public API nahi hai, isliye auto-trading shamil nahi.

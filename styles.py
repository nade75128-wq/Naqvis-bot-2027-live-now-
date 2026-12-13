"""Luxury dark + gold styling and small HTML helpers."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif; }
.stApp {
  background: radial-gradient(1200px 600px at 10% -10%, #1b1608 0%, transparent 60%),
              radial-gradient(900px 500px at 100% 0%, #10131f 0%, transparent 55%),
              #0A0A0F;
}
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 1100px; }

.brand { text-align:center; margin: 0 0 1.4rem 0; }
.brand h1 {
  font-family:'Playfair Display', serif; font-size: 2.6rem; margin:0;
  background: linear-gradient(90deg,#F6E7A7,#D4AF37 45%,#9C7A1B);
  -webkit-background-clip:text; background-clip:text; color:transparent;
  letter-spacing:.06em;
}
.brand p { color:#8f8a7a; margin:.3rem 0 0 0; letter-spacing:.18em;
  font-size:.75rem; text-transform:uppercase; }
.gold-line { height:1px; margin:1rem auto 0 auto; width:220px;
  background:linear-gradient(90deg,transparent,#D4AF37,transparent); }

/* Generate button */
div.stButton > button {
  width:100%; padding:.9rem 1rem; font-weight:700; letter-spacing:.14em;
  text-transform:uppercase; border-radius:14px; border:1px solid #D4AF37;
  color:#0A0A0F; background:linear-gradient(135deg,#F6E7A7,#D4AF37 55%,#B8901E);
  box-shadow:0 0 24px rgba(212,175,55,.25); transition:all .2s ease;
}
div.stButton > button:hover {
  transform:translateY(-1px); box-shadow:0 0 34px rgba(212,175,55,.45);
  border-color:#F6E7A7; color:#0A0A0F;
}
div.stButton > button:active { transform:translateY(0); }

[data-testid="stSidebar"] { background:#0E0E14; border-right:1px solid #2a2417; }

.sig { border-radius:22px; padding:1.8rem 1.2rem; text-align:center;
  margin:1.2rem 0; border:1px solid; backdrop-filter: blur(6px); }
.sig .top { color:#a9a393; letter-spacing:.2em; font-size:.75rem; text-transform:uppercase; }
.sig .main { font-family:'Playfair Display', serif; font-size:3.4rem;
  font-weight:700; margin:.4rem 0; letter-spacing:.05em; }
.sig .sub { color:#cfc9b8; font-size:.95rem; }
.sig .chips { margin-top:1rem; }
.chip { display:inline-block; padding:.3rem .8rem; margin:.2rem; border-radius:999px;
  font-size:.78rem; border:1px solid #3a3320; color:#e8e1c8; background:#15141c; }

.sig.call { background:linear-gradient(160deg,rgba(46,204,113,.14),rgba(10,10,15,.6));
  border-color:#2ECC71; box-shadow:0 0 40px rgba(46,204,113,.25); }
.sig.call .main { color:#2ECC71; }
.sig.put { background:linear-gradient(160deg,rgba(231,76,60,.14),rgba(10,10,15,.6));
  border-color:#E74C3C; box-shadow:0 0 40px rgba(231,76,60,.25); }
.sig.put .main { color:#E74C3C; }
.sig.wait { background:linear-gradient(160deg,rgba(212,175,55,.10),rgba(10,10,15,.6));
  border-color:#6b5a1f; }
.sig.wait .main { color:#D4AF37; }

.bar { height:8px; border-radius:99px; background:#1d1b14; overflow:hidden; margin:.9rem auto 0; max-width:360px; }
.bar > span { display:block; height:100%; border-radius:99px;
  background:linear-gradient(90deg,#9C7A1B,#F6E7A7); }

.disclaimer { color:#7d7868; font-size:.75rem; text-align:center; margin-top:2rem;
  border-top:1px solid #221e12; padding-top:1rem; }
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def header(name: str, tagline: str) -> None:
    st.markdown(
        f'<div class="brand"><h1>{name}</h1><p>{tagline}</p>'
        f'<div class="gold-line"></div></div>',
        unsafe_allow_html=True,
    )


def signal_card(direction, strength, pair, platform, expiry, price, when, agree, total):
    cls = {"CALL": "call", "PUT": "put"}.get(direction, "wait")
    arrow = {"CALL": "&#9650;", "PUT": "&#9660;"}.get(direction, "&#9679;")
    if direction == "NO TRADE":
        sub = "Market mixed hai - is waqt trade skip karna behtar hai."
    else:
        sub = f"Next candle par entry, expiry: <b>{expiry}</b>"
    html = (
        f'<div class="sig {cls}">'
        f'<div class="top">{platform} &middot; {pair}</div>'
        f'<div class="main">{arrow} {direction}</div>'
        f'<div class="sub">{sub}</div>'
        f'<div class="bar"><span style="width:{strength}%"></span></div>'
        f'<div class="chips">'
        f'<span class="chip">Strength {strength}%</span>'
        f'<span class="chip">Indicators agree {agree}/{total}</span>'
        f'<span class="chip">Price {price:.5f}</span>'
        f'<span class="chip">Last candle {when}</span>'
        f'</div></div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def disclaimer() -> None:
    st.markdown(
        '<div class="disclaimer">Educational analysis tool. Signals indicators par based hain '
        'aur profit ki guarantee nahi. Binary options high-risk hain - sirf wahi paisa lagayen '
        'jo kho sakte hain, aur pehle demo account par test karein. '
        'Not affiliated with Quotex or Pocket Option.</div>',
        unsafe_allow_html=True,
    )

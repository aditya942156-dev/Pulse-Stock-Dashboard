import streamlit as st
import pandas as pd
from stock_data import (
    get_stock_info, get_history,
    resolve_symbol, is_indian, is_crypto,
)
from graph import build_candlestick, build_line

# ─────────────────────────────────────────────────────────────────────────────
#  Page config (MUST be first Streamlit call)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Pulse · Stock Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
#  Global CSS — Apple-glass aesthetic
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500&family=DM+Mono&display=swap');

:root {
  --bg:        #05080f;
  --bg2:       #080d1a;
  --glass:     rgba(255,255,255,0.045);
  --glass-b:   rgba(255,255,255,0.09);
  --accent:    #38bdf8;
  --accent2:   #818cf8;
  --green:     #22c55e;
  --red:       #ef4444;
  --gold:      #f59e0b;
  --text:      #e2e8f0;
  --muted:     #64748b;
  --border:    rgba(255,255,255,0.08);
  --blur:      blur(22px) saturate(160%);
  --r:         16px;
}

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stApp"] {
  background: radial-gradient(ellipse 140% 90% at 50% -10%,
              rgba(56,189,248,0.08) 0%, var(--bg) 55%) var(--bg) !important;
  color: var(--text) !important;
}
[data-testid="stHeader"],
[data-testid="stToolbar"] { background: transparent !important; }

[data-testid="stSidebar"] {
  background: rgba(5,8,15,0.85) !important;
  backdrop-filter: var(--blur) !important;
  border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] .stSelectbox > div,
[data-testid="stSidebar"] .stTextInput > div > div {
  background: var(--glass) !important;
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
}

/* Hero */
.hero { text-align:center; padding:2.4rem 0 1.2rem; }
.hero-word {
  font-family:'Playfair Display',serif; font-weight:900;
  font-size:clamp(3.2rem,7vw,5.5rem);
  background:linear-gradient(135deg,#38bdf8 0%,#818cf8 50%,#f59e0b 100%);
  -webkit-background-clip:text; -webkit-text-fill-color:transparent;
  background-clip:text; letter-spacing:-0.02em; line-height:1;
}
.hero-sub {
  font-family:'DM Mono',monospace; font-size:0.78rem;
  letter-spacing:0.28em; color:var(--muted);
  text-transform:uppercase; margin-top:0.55rem;
}
.hero-line {
  width:60px; height:2px;
  background:linear-gradient(90deg,var(--accent),var(--accent2));
  margin:1.1rem auto 0; border-radius:2px;
}

/* Metric cards */
.metric-row { display:flex; gap:14px; flex-wrap:wrap; margin-bottom:1.5rem; }
.metric-card {
  flex:1 1 180px;
  background:var(--glass); backdrop-filter:var(--blur);
  -webkit-backdrop-filter:var(--blur);
  border:1px solid var(--glass-b); border-radius:var(--r);
  padding:1.2rem 1.4rem;
  transition:border-color .25s, transform .2s;
}
.metric-card:hover { border-color:rgba(56,189,248,0.3); transform:translateY(-3px); }
.metric-label {
  font-family:'DM Mono',monospace; font-size:0.65rem;
  letter-spacing:0.18em; color:var(--muted);
  text-transform:uppercase; margin-bottom:0.45rem;
}
.metric-val {
  font-family:'DM Mono',monospace; font-size:1.45rem;
  font-weight:600; color:var(--text); line-height:1;
}
.metric-delta-pos { font-size:0.78rem; color:var(--green); font-family:'DM Mono',monospace; margin-top:0.3rem; }
.metric-delta-neg { font-size:0.78rem; color:var(--red);   font-family:'DM Mono',monospace; margin-top:0.3rem; }

/* Stock header */
.stock-header { display:flex; align-items:center; gap:1rem; margin-bottom:1.5rem; flex-wrap:wrap; }
.stock-name { font-family:'Playfair Display',serif; font-size:2rem; font-weight:700; color:var(--text); }
.stock-ticker-badge {
  font-family:'DM Mono',monospace; font-size:0.72rem;
  background:rgba(56,189,248,0.12); color:var(--accent);
  border:1px solid rgba(56,189,248,0.25); border-radius:6px;
  padding:0.25rem 0.7rem; letter-spacing:0.1em;
}
.exch-badge {
  font-family:'DM Mono',monospace; font-size:0.68rem;
  background:rgba(129,140,248,0.12); color:var(--accent2);
  border:1px solid rgba(129,140,248,0.22); border-radius:6px;
  padding:0.25rem 0.7rem; letter-spacing:0.1em;
}
.inr-badge {
  font-family:'DM Mono',monospace; font-size:0.68rem;
  background:rgba(34,197,94,0.12); color:var(--green);
  border:1px solid rgba(34,197,94,0.22); border-radius:6px;
  padding:0.25rem 0.7rem; letter-spacing:0.1em;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
  background:var(--glass) !important; backdrop-filter:var(--blur);
  border-radius:12px !important; border:1px solid var(--border) !important;
  padding:4px !important; gap:4px !important;
}
.stTabs [data-baseweb="tab"] {
  font-family:'DM Sans',sans-serif !important; font-size:0.83rem !important;
  color:var(--muted) !important; border-radius:9px !important;
  padding:0.45rem 1.1rem !important; background:transparent !important;
  border:none !important; transition:all .2s !important;
}
.stTabs [aria-selected="true"] { background:rgba(56,189,248,0.15) !important; color:var(--accent) !important; }

/* Chart hint */
.chart-hint { font-family:'DM Mono',monospace; font-size:0.68rem; color:var(--muted); text-align:center; margin-top:0.5rem; letter-spacing:0.06em; }
.chart-hint span { color:var(--accent); }

/* Info grid */
.info-grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
.info-row {
  display:flex; justify-content:space-between;
  background:var(--glass); border:1px solid var(--border);
  border-radius:10px; padding:0.65rem 0.9rem;
  font-family:'DM Sans',sans-serif; font-size:0.83rem;
}
.info-key { color:var(--muted); }
.info-val { color:var(--text); font-weight:500; }
.rec-buy  { color:var(--green); font-weight:600; }
.rec-sell { color:var(--red);   font-weight:600; }
.rec-hold { color:var(--gold);  font-weight:600; }

[data-testid="stDataFrame"] { border-radius:12px; overflow:hidden; }
::-webkit-scrollbar { width:6px; height:6px; }
::-webkit-scrollbar-track { background:transparent; }
::-webkit-scrollbar-thumb { background:rgba(56,189,248,0.2); border-radius:3px; }

.footer {
  position:fixed; bottom:0; left:0; width:100%;
  background:linear-gradient(0deg,rgba(5,8,15,0.97) 60%,transparent);
  text-align:center; font-family:'DM Mono',monospace;
  font-size:0.68rem; color:var(--muted);
  padding:8px 0 6px; letter-spacing:0.1em; pointer-events:none;
}
.stSpinner > div { border-top-color:var(--accent) !important; }
[data-testid="stPlotlyChart"] {
  border-radius:14px; overflow:hidden;
  border:1px solid var(--border);
  box-shadow:0 24px 64px rgba(0,0,0,0.4);
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  Constants
# ─────────────────────────────────────────────────────────────────────────────
EXCHANGE_RATE = 83.5   # USD → INR

POPULAR = [
    "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "TATAMOTORS.NS",
    "ZOMATO.NS", "ADANIENT.NS", "SBIN.NS", "ICICIBANK.NS", "LT.NS",
    "AAPL", "TSLA", "NVDA", "MSFT", "GOOGL", "AMZN", "META",
    "BTC-USD", "ETH-USD", "SOL-USD",
]
PERIODS = {
    "1 Week": "1wk", "1 Month": "1mo", "3 Months": "3mo",
    "6 Months": "6mo", "1 Year": "1y", "5 Years": "5y",
}

# ─────────────────────────────────────────────────────────────────────────────
#  Helpers — every value shown in ₹
# ─────────────────────────────────────────────────────────────────────────────
def to_inr(amount: float, symbol: str) -> float:
    if is_indian(symbol):
        return float(amount)
    return float(amount) * EXCHANGE_RATE   # USD → INR (US stocks & crypto both)

def fmt_price(amount, symbol: str) -> str:
    try:
        inr = to_inr(float(amount), symbol)
    except (TypeError, ValueError):
        return "N/A"
    if inr < 0.01:
        return f"₹{inr:,.8f}"
    if inr < 1:
        return f"₹{inr:,.4f}"
    return f"₹{inr:,.2f}"

def fmt_mcap(mcap, symbol: str) -> str:
    try:
        inr = to_inr(float(mcap), symbol)
    except (TypeError, ValueError):
        return "N/A"
    if inr == 0:
        return "N/A"
    cr = inr / 1e7
    if cr >= 1e5:
        return f"₹{cr/1e5:.2f}L Cr"
    return f"₹{cr:,.0f} Cr"

def rec_class(rec: str) -> str:
    r = str(rec).lower()
    if "buy" in r or "strong" in r: return "rec-buy"
    if "sell" in r: return "rec-sell"
    return "rec-hold"

def scale_df(df, symbol: str):
    """Convert OHLC to ₹ for chart display."""
    if df.empty:
        return df
    out = df.copy()
    if not is_indian(symbol):          # US stocks AND crypto → multiply by rate
        for col in ("Open", "High", "Low", "Close"):
            if col in out.columns:
                out[col] = out[col] * EXCHANGE_RATE
    return out

def pct_fmt(v) -> str:
    try:
        return f"{float(v)*100:.1f}%"
    except (TypeError, ValueError):
        return str(v)

def safe_fmt(val, symbol):
    return fmt_price(val, symbol) if isinstance(val, (int, float)) and val else "N/A"

# ─────────────────────────────────────────────────────────────────────────────
#  Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:1rem 0 1.5rem;'>
      <span style='font-family:"Playfair Display",serif;font-size:1.6rem;
                   background:linear-gradient(135deg,#38bdf8,#818cf8);
                   -webkit-background-clip:text;-webkit-text-fill-color:transparent;'>
        Pulse
      </span>

    </div>
    """, unsafe_allow_html=True)

    st.markdown("**Quick Pick**")
    selected_popular = st.selectbox("Quick Pick", POPULAR, label_visibility="collapsed")

    st.markdown("**Search Any Stock / Crypto**")
    manual_input = st.text_input(
        "Search Stock", placeholder="",
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("**Chart Settings**")
    period_label = st.selectbox("Period", list(PERIODS.keys()), index=3)
    chart_type   = st.radio("Chart Type", ["Candlestick", "Line / Area"], horizontal=True)
    show_ma20    = st.checkbox("MA 20",           value=True)
    show_ma50    = st.checkbox("MA 50",           value=False)
    show_bb      = st.checkbox("Bollinger Bands", value=False)
    show_vol     = st.checkbox("Volume Bars",     value=False)



# ─────────────────────────────────────────────────────────────────────────────
#  Resolve symbol
# ─────────────────────────────────────────────────────────────────────────────
raw_input = manual_input.strip() if manual_input.strip() else selected_popular
resolved  = resolve_symbol(raw_input)

if resolved != raw_input.upper() and manual_input.strip():
    st.info(f"🔍  Resolved **{raw_input}** → **{resolved}**")

period = PERIODS[period_label]

# ─────────────────────────────────────────────────────────────────────────────
#  Hero
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-word">Pulse</div>
  <div class="hero-sub">Real-time market intelligence &nbsp;·&nbsp; All prices in Indian Rupees (₹)</div>
  <div class="hero-line"></div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────────────────────────────────────
if resolved:
    with st.spinner(f"Fetching {resolved} …"):
        info    = get_stock_info(resolved)
        history = get_history(resolved, period)

    if info is None or history.empty:
        st.error(f"⚠️  No data found for **{resolved}**. Try another name or ticker.", icon="🚫")
        st.stop()

    # Header
    exch_label = ("Crypto" if is_crypto(resolved)
                  else ("NSE / BSE" if is_indian(resolved)
                        else info.get("exchange", "US")))
    st.markdown(f"""
    <div class="stock-header">
      <span class="stock-name">{info['name']}</span>
      <span class="stock-ticker-badge">{resolved}</span>
      <span class="exch-badge">{exch_label}</span>
      <span class="inr-badge">₹ INR</span>
    </div>
    """, unsafe_allow_html=True)

    # Metrics
    prev = info.get("prev_close") or (history["Close"].iloc[-2] if len(history) > 1 else info["price"])
    pct  = ((info["price"] - prev) / prev * 100) if prev else 0
    dcls = "metric-delta-pos" if pct >= 0 else "metric-delta-neg"
    dsym = "▲" if pct >= 0 else "▼"

    st.markdown(f"""
    <div class="metric-row">
      <div class="metric-card">
        <div class="metric-label">Current Price</div>
        <div class="metric-val">{fmt_price(info['price'], resolved)}</div>
        <div class="{dcls}">{dsym} {abs(pct):.2f}% today</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Day High</div>
        <div class="metric-val" style="color:#22c55e">{safe_fmt(info['high'], resolved)}</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Day Low</div>
        <div class="metric-val" style="color:#ef4444">{safe_fmt(info['low'], resolved)}</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">52W High</div>
        <div class="metric-val">{safe_fmt(info['52w_high'], resolved)}</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">52W Low</div>
        <div class="metric-val">{safe_fmt(info['52w_low'], resolved)}</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Market Cap</div>
        <div class="metric-val">{fmt_mcap(info['marketCap'], resolved)}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Tabs
    tab1, tab2, tab3 = st.tabs([
        "📊  Chart & Indicators",
        "🏢  Company Profile",
        "📋  Raw Data",
    ])

    plot_df = scale_df(history, resolved)   # already in ₹

    # TAB 1 ── Chart
    with tab1:
        if chart_type == "Candlestick":
            fig = build_candlestick(
                plot_df.copy(), resolved,
                show_ma20=show_ma20, show_ma50=show_ma50,
                show_bb=show_bb, show_volume=show_vol,
                price_label="Price (₹)",
            )
        else:
            fig = build_line(plot_df.copy(), resolved, price_label="Price (₹)")

        st.plotly_chart(
            fig, use_container_width=True,
            config=dict(
                scrollZoom=True, displayModeBar=True, displaylogo=False,
                modeBarButtonsToRemove=["lasso2d", "select2d", "autoScale2d"],
                toImageButtonOptions=dict(format="png", filename=f"{resolved}_chart"),
            ),
        )


    # TAB 2 ── Company Profile
    with tab2:
        rec  = str(info.get("recommendation", "N/A")).replace("-", " ").title()
        rcls = rec_class(rec)
        tm   = info.get("target_mean")
        rows = [
            ("Sector",         info.get("sector",   "N/A")),
            ("Industry",       info.get("industry", "N/A")),
            ("Country",        info.get("country",  "N/A")),
            ("Native Currency",f"{info.get('currency','N/A')} → ₹ INR"),
            ("P/E Ratio",      str(round(info["pe_ratio"],2)) if isinstance(info.get("pe_ratio"),(int,float)) else "N/A"),
            ("EPS",            str(info.get("eps","N/A"))),
            ("Beta",           str(round(info["beta"],2)) if isinstance(info.get("beta"),(int,float)) else "N/A"),
            ("Div. Yield",     pct_fmt(info.get("div_yield",0))),
            ("Profit Margin",  pct_fmt(info.get("profit_margin","N/A"))),
            ("Revenue Growth", pct_fmt(info.get("revenue_growth","N/A"))),
            ("Debt / Equity",  str(info.get("debt_to_equity","N/A"))),
            ("ROE",            pct_fmt(info.get("roe","N/A"))),
            ("Analyst Target", fmt_price(tm, resolved) if isinstance(tm,(int,float)) else "N/A"),
            ("Analyst Count",  str(info.get("analyst_count","N/A"))),
            ("Recommendation", f'<span class="{rcls}">{rec}</span>'),
            ("Website",        f'<a href="{info["website"]}" target="_blank" style="color:#38bdf8">{info["website"]}</a>'
                               if info.get("website") else "N/A"),
        ]
        cells = "".join(
            f'<div class="info-row">'
            f'<span class="info-key">{k}</span>'
            f'<span class="info-val">{v}</span>'
            f'</div>'
            for k, v in rows
        )
        st.markdown(f'<div class="info-grid">{cells}</div>', unsafe_allow_html=True)
        if info.get("description"):
            st.markdown("<br>", unsafe_allow_html=True)
            with st.expander("📄 Business Description"):
                st.write(info["description"])

    # TAB 3 ── Raw Data
    with tab3:
        st.markdown(
            "<p style='font-family:DM Mono,monospace;font-size:0.75rem;"
            "color:#64748b;'>All OHLC values converted to ₹</p>",
            unsafe_allow_html=True
        )
        display_df = plot_df[["Open","High","Low","Close","Volume"]].copy()
        display_df.index = display_df.index.strftime("%Y-%m-%d")
        display_df = display_df.sort_index(ascending=False)
        st.dataframe(
            display_df.style.format({
                "Open":  "₹{:,.2f}", "High":  "₹{:,.2f}",
                "Low":   "₹{:,.2f}", "Close": "₹{:,.2f}",
                "Volume": "{:,.0f}",
            }),
            use_container_width=True, height=480,
        )



# Footer
st.markdown("""
<div class="footer">
  Created by &nbsp;Aditya Rajguru (2406164) &nbsp;·&nbsp;
  Microproject: Smart Stock Price Dashboard &nbsp;·&nbsp; All prices in ₹ INR
</div>
""", unsafe_allow_html=True)
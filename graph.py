import numpy as np
import plotly.graph_objects as go
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Colour tokens ─────────────────────────────────────────────────────────────
DARK_BG  = "#0a0f1e"
GRID_CLR = "rgba(255,255,255,0.07)"
TEXT_CLR = "#e2e8f0"
ACCENT   = "#38bdf8"
GREEN    = "#22c55e"
RED      = "#ef4444"
ORANGE   = "#f97316"
PURPLE   = "#a78bfa"
SLATE    = "#94a3b8"


# ── Shared base layout ────────────────────────────────────────────────────────
def _base_layout(**extra):
    base = dict(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Mono, monospace", color=TEXT_CLR, size=12),
        xaxis=dict(
            showgrid=True,
            gridcolor=GRID_CLR,
            zeroline=False,
            showspikes=False,
            fixedrange=False,
            rangeselector=dict(
                buttons=[
                    dict(count=7,  label="1W", step="day",   stepmode="backward"),
                    dict(count=1,  label="1M", step="month", stepmode="backward"),
                    dict(count=3,  label="3M", step="month", stepmode="backward"),
                    dict(count=6,  label="6M", step="month", stepmode="backward"),
                    dict(count=1,  label="1Y", step="year",  stepmode="backward"),
                    dict(step="all", label="All"),
                ],
                bgcolor="rgba(255,255,255,0.06)",
                activecolor=ACCENT,
                bordercolor="rgba(255,255,255,0.1)",
                borderwidth=1,
                font=dict(color=TEXT_CLR, size=11),
                x=0,
                y=1.02,
            ),
            rangeslider=dict(
                visible=True,
                thickness=0.04,
                bgcolor="rgba(255,255,255,0.04)",
                bordercolor="rgba(255,255,255,0.08)",
                borderwidth=1,
            ),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor=GRID_CLR,
            zeroline=False,
            showspikes=False,
            fixedrange=False,
            title_font=dict(color=TEXT_CLR),
        ),
        hovermode="closest",
        hoverdistance=40,
        dragmode="pan",
        margin=dict(l=10, r=10, t=55, b=10),
        legend=dict(
            bgcolor="rgba(255,255,255,0.05)",
            bordercolor="rgba(255,255,255,0.1)",
            borderwidth=1,
            font=dict(size=11),
        ),
    )
    base.update(extra)
    return base


# ── Candlestick chart ─────────────────────────────────────────────────────────
def build_candlestick(df, symbol,
                      show_ma20=True, show_ma50=False,
                      show_bb=False, show_volume=False,
                      price_label="Price (₹)"):
    """
    Returns a Plotly Figure with candlestick OHLC and optional indicators.
    df must already have OHLC values in the display currency (₹).
    """
    fig = go.Figure()

    # ── Candlestick ───────────────────────────────────────────────────────────
    cd = np.column_stack([
        df["Open"].values,
        df["High"].values,
        df["Low"].values,
        df["Close"].values,
    ])

    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"],
        high=df["High"],
        low=df["Low"],
        close=df["Close"],
        name=symbol,
        increasing_line_color=GREEN,
        decreasing_line_color=RED,
        increasing_fillcolor=GREEN,
        decreasing_fillcolor=RED,
        customdata=cd,
        hovertemplate=(
            "<b>%{x|%d %b %Y}</b><br>"
            "Open : ₹%{customdata[0]:,.2f}<br>"
            "High : ₹%{customdata[1]:,.2f}<br>"
            "Low  : ₹%{customdata[2]:,.2f}<br>"
            "Close: ₹%{customdata[3]:,.2f}"
            "<extra></extra>"
        ),
        hoverlabel=dict(
            bgcolor="rgba(8,13,26,0.93)",
            bordercolor="rgba(56,189,248,0.5)",
            font=dict(color=TEXT_CLR, family="DM Mono, monospace", size=12),
            align="right",
            namelength=0,
        ),
    ))

    # ── MA 20 ─────────────────────────────────────────────────────────────────
    if show_ma20:
        ma20 = df["Close"].rolling(window=20, min_periods=1).mean()
        fig.add_trace(go.Scatter(
            x=df.index,
            y=ma20,
            name="MA 20",
            line=dict(color=ORANGE, width=1.5),
            hovertemplate="MA20: ₹%{y:,.2f}<extra></extra>",
            hoverlabel=dict(
                bgcolor="rgba(10,15,30,0.9)",
                font=dict(color=ORANGE, size=11),
            ),
        ))

    # ── MA 50 ─────────────────────────────────────────────────────────────────
    if show_ma50:
        ma50 = df["Close"].rolling(window=50, min_periods=1).mean()
        fig.add_trace(go.Scatter(
            x=df.index,
            y=ma50,
            name="MA 50",
            line=dict(color=PURPLE, width=1.5),
            hovertemplate="MA50: ₹%{y:,.2f}<extra></extra>",
            hoverlabel=dict(
                bgcolor="rgba(10,15,30,0.9)",
                font=dict(color=PURPLE, size=11),
            ),
        ))

    # ── Bollinger Bands ───────────────────────────────────────────────────────
    if show_bb:
        bb_mid = df["Close"].rolling(window=20, min_periods=1).mean()
        bb_std = df["Close"].rolling(window=20, min_periods=1).std().fillna(0)
        bb_up  = bb_mid + 2 * bb_std
        bb_dn  = bb_mid - 2 * bb_std

        fig.add_trace(go.Scatter(
            x=df.index, y=bb_up,
            name="BB Upper",
            line=dict(color=SLATE, width=1, dash="dot"),
            hovertemplate="BB↑: ₹%{y:,.2f}<extra></extra>",
            hoverlabel=dict(bgcolor="rgba(10,15,30,0.9)",
                            font=dict(color=SLATE, size=11)),
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=bb_dn,
            name="BB Lower",
            line=dict(color=SLATE, width=1, dash="dot"),
            fill="tonexty",
            fillcolor="rgba(148,163,184,0.07)",
            hovertemplate="BB↓: ₹%{y:,.2f}<extra></extra>",
            hoverlabel=dict(bgcolor="rgba(10,15,30,0.9)",
                            font=dict(color=SLATE, size=11)),
        ))

    # ── Volume bars (secondary y-axis) ───────────────────────────────────────
    if show_volume and "Volume" in df.columns:
        bar_colors = [
            GREEN if c >= o else RED
            for o, c in zip(df["Open"], df["Close"])
        ]
        fig.add_trace(go.Bar(
            x=df.index,
            y=df["Volume"],
            name="Volume",
            marker_color=bar_colors,
            opacity=0.35,
            yaxis="y2",
            hoverinfo="skip",
        ))
        fig.update_layout(
            yaxis2=dict(
                overlaying="y",
                side="right",
                showgrid=False,
                title="Volume",
                title_font=dict(color=TEXT_CLR),
                fixedrange=False,
            )
        )

    fig.update_layout(
        **_base_layout(
            title=dict(
                text=f"<b>{symbol}</b> — Price Chart",
                font=dict(size=18, color=TEXT_CLR),
                x=0.01,
            ),
            yaxis_title=price_label,
            height=540,
        )
    )
    return fig


# ── Line / Area chart ─────────────────────────────────────────────────────────
def build_line(df, symbol, price_label="Price (₹)"):
    """Simple close-price area chart."""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df.index,
        y=df["Close"],
        name=symbol,
        line=dict(color=ACCENT, width=2),
        fill="tozeroy",
        fillcolor="rgba(56,189,248,0.08)",
        hovertemplate="₹%{y:,.2f}<extra></extra>",
        hoverlabel=dict(
            bgcolor="rgba(8,13,26,0.93)",
            bordercolor=ACCENT,
            font=dict(color=TEXT_CLR, family="DM Mono, monospace", size=12),
        ),
    ))

    fig.update_layout(
        **_base_layout(
            title=dict(
                text=f"<b>{symbol}</b> — Close Price",
                font=dict(size=18, color=TEXT_CLR),
                x=0.01,
            ),
            yaxis_title=price_label,
            height=540,
        )
    )
    return fig


# ── Normalised comparison chart ───────────────────────────────────────────────
def build_comparison(df_main, symbol_main, df_idx, symbol_idx):
    """
    Compares two tickers on a normalised % return basis.
    Both dataframes must already be in the same currency (₹).
    """
    fig = go.Figure()

    def _norm(df):
        s = df["Close"].dropna()
        if s.empty or s.iloc[0] == 0:
            return s * 0
        return (s / s.iloc[0] - 1) * 100

    fig.add_trace(go.Scatter(
        x=df_main.index,
        y=_norm(df_main),
        name=symbol_main,
        line=dict(color=ACCENT, width=2),
        hovertemplate="%{y:.2f}%<extra>" + symbol_main + "</extra>",
        hoverlabel=dict(
            bgcolor="rgba(8,13,26,0.93)",
            font=dict(color=ACCENT, size=12),
        ),
    ))

    fig.add_trace(go.Scatter(
        x=df_idx.index,
        y=_norm(df_idx),
        name=symbol_idx,
        line=dict(color=ORANGE, width=2, dash="dash"),
        hovertemplate="%{y:.2f}%<extra>" + symbol_idx + "</extra>",
        hoverlabel=dict(
            bgcolor="rgba(8,13,26,0.93)",
            font=dict(color=ORANGE, size=12),
        ),
    ))

    fig.add_hline(y=0, line_dash="dot", line_color=GRID_CLR)

    fig.update_layout(
        **_base_layout(
            title=dict(
                text=(f"<b>{symbol_main}</b> vs "
                      f"<b>{symbol_idx}</b> — Normalised Return (%)"),
                font=dict(size=16, color=TEXT_CLR),
                x=0.01,
            ),
            yaxis_title="Return (%)",
            height=500,
        )
    )
    return fig


# ── Legacy matplotlib for tkinter (main.py) ───────────────────────────────────
def plot_graph(df, symbol):
    """Dark-themed matplotlib chart used by the tkinter GUI."""
    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(11, 5))
    fig.patch.set_facecolor(DARK_BG)
    ax.set_facecolor("#0d1425")

    ax.plot(df.index, df["Close"], linewidth=2, color=ACCENT)
    ax.fill_between(df.index, df["Close"], alpha=0.12, color=ACCENT)

    ma20 = df["Close"].rolling(window=20, min_periods=1).mean()
    ax.plot(df.index, ma20, linewidth=1.5, color=ORANGE,
            linestyle="--", label="MA 20")

    ax.set_title(f"{symbol} — Price Trend (₹)",
                 fontsize=14, color=TEXT_CLR, pad=12)
    ax.set_xlabel("Date",        color=SLATE)
    ax.set_ylabel("Close (₹)",   color=SLATE)
    ax.tick_params(colors="#64748b")
    ax.grid(True, linestyle="--", alpha=0.22, color="#334155")
    ax.legend(facecolor="#1e293b", edgecolor="#334155", labelcolor=TEXT_CLR)
    fig.tight_layout()
    plt.show()
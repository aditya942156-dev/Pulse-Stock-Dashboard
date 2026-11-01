import tkinter as tk
from tkinter import ttk, messagebox
from stock_data import get_stock_info, get_history, resolve_symbol, is_crypto, is_indian
from graph import plot_graph
import matplotlib
matplotlib.use("TkAgg")

# ─── Palette ──────────────────────────────────────────────────────────────────
BG        = "#05080f"
BG2       = "#0d1425"
ACCENT    = "#38bdf8"
GREEN     = "#22c55e"
RED       = "#ef4444"
TEXT      = "#e2e8f0"
MUTED     = "#64748b"
EXCHANGE  = 83.5

# ─── Format helpers ───────────────────────────────────────────────────────────
def fmt_price(val, symbol):
    try:
        val = float(val)
    except (TypeError, ValueError):
        return str(val)
    if is_crypto(symbol):
        return f"${val:,.4f}" if val < 1 else f"${val:,.2f}"
    if is_indian(symbol):
        return f"₹{val:,.2f}"
    return f"₹{val * EXCHANGE:,.2f}"

# ─── Main action ──────────────────────────────────────────────────────────────
def check_stock():
    raw = entry_symbol.get().strip()
    if not raw:
        messagebox.showwarning("Input Required", "Please enter a stock name or symbol.")
        return

    resolved = resolve_symbol(raw)
    if resolved != raw.upper():
        status_var.set(f"Resolved '{raw}'  →  {resolved}")

    info = get_stock_info(resolved)
    if info is None:
        messagebox.showerror("Not Found",
            f"No data found for '{resolved}'.\nTry a different name or symbol.")
        return

    # Populate treeview
    for row in tree.get_children():
        tree.delete(row)

    price    = info.get("price", 0)
    prev     = info.get("prev_close") or price
    pct      = ((price - prev) / prev * 100) if prev else 0
    chg_sym  = "▲" if pct >= 0 else "▼"
    chg_clr  = GREEN if pct >= 0 else RED

    rows = [
        ("Symbol",         resolved),
        ("Company",        info.get("name","N/A")),
        ("Price",          fmt_price(price, resolved)),
        ("Change",         f"{chg_sym} {abs(pct):.2f}%"),
        ("Day High",       fmt_price(info.get("high",0), resolved)),
        ("Day Low",        fmt_price(info.get("low",0),  resolved)),
        ("Open",           fmt_price(info.get("open",0), resolved)),
        ("Prev Close",     fmt_price(info.get("prev_close",0), resolved)),
        ("Volume",         f"{info.get('volume',0):,}"),
        ("52W High",       fmt_price(info.get("52w_high",0), resolved)),
        ("52W Low",        fmt_price(info.get("52w_low",0),  resolved)),
        ("P/E Ratio",      str(info.get("pe_ratio","N/A"))),
        ("EPS",            str(info.get("eps","N/A"))),
        ("Beta",           str(info.get("beta","N/A"))),
        ("Sector",         info.get("sector","N/A")),
        ("Industry",       info.get("industry","N/A")),
        ("Recommendation", str(info.get("recommendation","N/A")).replace("-"," ").title()),
    ]

    for i, (k, v) in enumerate(rows):
        tag = "change" if k == "Change" else ("alt" if i % 2 == 0 else "")
        tree.insert("", "end", values=(k, v), tags=(tag,))

    tree.tag_configure("change", foreground=chg_clr)
    tree.tag_configure("alt",    background=BG2)

    # Plot graph
    history = get_history(resolved)
    if history is not None and not history.empty:
        import matplotlib.pyplot as plt
        import streamlit as st   # won't be available in tkinter; use pyplot directly
        from graph import plot_graph as _pg
        # Use matplotlib directly for tkinter context
        import matplotlib.pyplot as plt
        plt.style.use("dark_background")
        fig, ax = plt.subplots(figsize=(11, 4))
        fig.patch.set_facecolor(BG)
        ax.set_facecolor(BG2)
        ax.plot(history.index, history["Close"], color=ACCENT, linewidth=2)
        ax.fill_between(history.index, history["Close"], alpha=0.12, color=ACCENT)
        ma20 = history["Close"].rolling(20).mean()
        ax.plot(history.index, ma20, color="#f97316", linewidth=1.5,
                linestyle="--", label="MA 20")
        ax.set_title(f"{resolved} — Price Trend", color=TEXT, fontsize=13, pad=12)
        ax.set_xlabel("Date", color=MUTED)
        ax.set_ylabel("Close Price", color=MUTED)
        ax.tick_params(colors=MUTED)
        ax.grid(True, linestyle="--", alpha=0.2, color="#334155")
        ax.legend(facecolor=BG2, edgecolor="#334155", labelcolor=TEXT)
        fig.tight_layout()
        plt.show()

# ─── GUI build ────────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Pulse — Smart Stock Checker")
root.geometry("720x560")
root.configure(bg=BG)
root.resizable(True, True)

# Title bar
title_frame = tk.Frame(root, bg=BG)
title_frame.pack(fill="x", padx=24, pady=(18, 4))
tk.Label(title_frame, text="Pulse", bg=BG, fg=ACCENT,
         font=("Georgia", 22, "bold")).pack(side="left")
tk.Label(title_frame, text="  Stock Price Checker", bg=BG, fg=MUTED,
         font=("Helvetica", 12)).pack(side="left", pady=4)

# Search bar
search_frame = tk.Frame(root, bg=BG)
search_frame.pack(fill="x", padx=24, pady=8)

tk.Label(search_frame, text="Stock / Crypto name or symbol:",
         bg=BG, fg=MUTED, font=("Helvetica", 10)).pack(side="left", padx=(0,8))

entry_symbol = tk.Entry(search_frame, width=26, bg=BG2, fg=TEXT,
                        insertbackground=ACCENT,
                        relief="flat", bd=6,
                        font=("Courier New", 11))
entry_symbol.pack(side="left", padx=(0,8))
entry_symbol.bind("<Return>", lambda e: check_stock())

tk.Button(search_frame, text="Search", command=check_stock,
          bg=ACCENT, fg=BG, font=("Helvetica", 10, "bold"),
          relief="flat", padx=14, pady=4,
          activebackground="#0ea5e9", activeforeground=BG,
          cursor="hand2").pack(side="left")

# Status bar
status_var = tk.StringVar(value="")
tk.Label(root, textvariable=status_var, bg=BG, fg=MUTED,
         font=("Courier New", 9)).pack(anchor="w", padx=28)

# Treeview
cols = ("Parameter", "Value")
frame_tree = tk.Frame(root, bg=BG)
frame_tree.pack(fill="both", expand=True, padx=24, pady=(6,16))

style = ttk.Style()
style.theme_use("default")
style.configure("Dark.Treeview",
    background=BG2, foreground=TEXT, fieldbackground=BG2,
    rowheight=26, font=("Helvetica", 10))
style.configure("Dark.Treeview.Heading",
    background=BG, foreground=ACCENT, font=("Helvetica", 10, "bold"))
style.map("Dark.Treeview",
    background=[("selected", "#1e3a5f")],
    foreground=[("selected", TEXT)])

tree = ttk.Treeview(frame_tree, columns=cols, show="headings",
                    height=17, style="Dark.Treeview")
tree.heading("Parameter", text="Parameter")
tree.heading("Value",     text="Value")
tree.column("Parameter",  width=180, anchor="w")
tree.column("Value",      width=480, anchor="w")

vsb = ttk.Scrollbar(frame_tree, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=vsb.set)
vsb.pack(side="right", fill="y")
tree.pack(fill="both", expand=True)

# Footer
tk.Label(root, text="Aditya Rajguru (2406164)  ·  Microproject: Smart Stock Price Dashboard",
         bg=BG, fg=MUTED, font=("Helvetica", 8)).pack(pady=(0,6))

root.mainloop()
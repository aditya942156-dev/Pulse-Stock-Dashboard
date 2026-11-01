import yfinance as yf
import pandas as pd
import requests
import time

# ─────────────────────────────────────────────
#  In-memory cache
# ─────────────────────────────────────────────
_cache = {}
CACHE_TTL = 60  # seconds

def _cached(key, fn):
    now = time.time()
    if key in _cache and now - _cache[key]["ts"] < CACHE_TTL:
        return _cache[key]["data"]
    result = fn()
    _cache[key] = {"ts": now, "data": result}
    return result

# ─────────────────────────────────────────────
#  Crypto map  (name / abbreviation → Yahoo ticker)
# ─────────────────────────────────────────────
_CRYPTO_MAP = {
    # Bitcoin
    "bitcoin": "BTC-USD", "btc": "BTC-USD",
    # Ethereum
    "ethereum": "ETH-USD", "eth": "ETH-USD",
    # Tether
    "tether": "USDT-USD", "usdt": "USDT-USD",
    # BNB / Binance
    "bnb": "BNB-USD", "binance coin": "BNB-USD", "binance": "BNB-USD",
    # Solana
    "solana": "SOL-USD", "sol": "SOL-USD",
    # XRP / Ripple
    "xrp": "XRP-USD", "ripple": "XRP-USD",
    # USDC
    "usdc": "USDC-USD", "usd coin": "USDC-USD",
    # Dogecoin
    "dogecoin": "DOGE-USD", "doge": "DOGE-USD",
    # Cardano
    "cardano": "ADA-USD", "ada": "ADA-USD",
    # Avalanche
    "avalanche": "AVAX-USD", "avax": "AVAX-USD",
    # Shiba Inu
    "shiba": "SHIB-USD", "shib": "SHIB-USD", "shiba inu": "SHIB-USD",
    # Polkadot
    "polkadot": "DOT-USD", "dot": "DOT-USD",
    # Chainlink
    "chainlink": "LINK-USD", "link": "LINK-USD",
    # Tron
    "tron": "TRX-USD", "trx": "TRX-USD",
    # Polygon / Matic
    "polygon": "MATIC-USD", "matic": "MATIC-USD",
    # Litecoin
    "litecoin": "LTC-USD", "ltc": "LTC-USD",
    # Bitcoin Cash
    "bitcoin cash": "BCH-USD", "bch": "BCH-USD",
    # Near Protocol
    "near": "NEAR-USD", "near protocol": "NEAR-USD",
    # Uniswap
    "uniswap": "UNI-USD", "uni": "UNI-USD",
    # Internet Computer
    "internet computer": "ICP-USD", "icp": "ICP-USD",
    # Aptos
    "aptos": "APT-USD", "apt": "APT-USD",
    # Sui
    "sui": "SUI-USD",
    # Pepe
    "pepe": "PEPE-USD",
    # Stellar
    "stellar": "XLM-USD", "xlm": "XLM-USD",
    # Cosmos
    "cosmos": "ATOM-USD", "atom": "ATOM-USD",
    # Monero
    "monero": "XMR-USD", "xmr": "XMR-USD",
    # Filecoin
    "filecoin": "FIL-USD", "fil": "FIL-USD",
    # Hedera
    "hedera": "HBAR-USD", "hbar": "HBAR-USD",
    # Cronos
    "cronos": "CRO-USD", "cro": "CRO-USD",
    # VeChain
    "vechain": "VET-USD", "vet": "VET-USD",
    # Aave
    "aave": "AAVE-USD",
    # Maker
    "maker": "MKR-USD", "mkr": "MKR-USD",
    # Injective
    "injective": "INJ-USD", "inj": "INJ-USD",
    # Render
    "render": "RNDR-USD", "rndr": "RNDR-USD",
    # Arbitrum
    "arbitrum": "ARB-USD", "arb": "ARB-USD",
    # Optimism
    "optimism": "OP-USD",
    # Fantom
    "fantom": "FTM-USD", "ftm": "FTM-USD",
    # Theta
    "theta": "THETA-USD",
    # Kaspa
    "kaspa": "KAS-USD", "kas": "KAS-USD",
    # World Coin
    "worldcoin": "WLD-USD", "wld": "WLD-USD",
    # Floki
    "floki": "FLOKI-USD",
    # Bonk
    "bonk": "BONK-USD",
    # WIF / dogwifhat
    "dogwifhat": "WIF-USD", "wif": "WIF-USD",
}

# ─────────────────────────────────────────────
#  Indian NSE lookup table  (common names → ticker)
# ─────────────────────────────────────────────
_INDIAN_MAP = {
    "reliance": "RELIANCE.NS", "ril": "RELIANCE.NS",
    "tcs": "TCS.NS", "tata consultancy": "TCS.NS",
    "infosys": "INFY.NS", "infy": "INFY.NS",
    "hdfc bank": "HDFCBANK.NS", "hdfcbank": "HDFCBANK.NS", "hdfc": "HDFCBANK.NS",
    "icici bank": "ICICIBANK.NS", "icicibank": "ICICIBANK.NS", "icici": "ICICIBANK.NS",
    "sbi": "SBIN.NS", "state bank": "SBIN.NS", "state bank of india": "SBIN.NS",
    "wipro": "WIPRO.NS",
    "hcl": "HCLTECH.NS", "hcltech": "HCLTECH.NS",
    "bajaj finance": "BAJFINANCE.NS", "bajfinance": "BAJFINANCE.NS",
    "bharti airtel": "BHARTIARTL.NS", "airtel": "BHARTIARTL.NS",
    "asian paints": "ASIANPAINT.NS", "asianpaint": "ASIANPAINT.NS",
    "maruti": "MARUTI.NS", "maruti suzuki": "MARUTI.NS",
    "tata motors": "TATAMOTORS.NS", "tatamotors": "TATAMOTORS.NS",
    "sun pharma": "SUNPHARMA.NS", "sunpharma": "SUNPHARMA.NS",
    "ongc": "ONGC.NS",
    "ntpc": "NTPC.NS",
    "power grid": "POWERGRID.NS", "powergrid": "POWERGRID.NS",
    "tata steel": "TATASTEEL.NS", "tatasteel": "TATASTEEL.NS",
    "jsw steel": "JSWSTEEL.NS", "jswsteel": "JSWSTEEL.NS",
    "itc": "ITC.NS",
    "kotak": "KOTAKBANK.NS", "kotak mahindra": "KOTAKBANK.NS", "kotakbank": "KOTAKBANK.NS",
    "axis bank": "AXISBANK.NS", "axisbank": "AXISBANK.NS",
    "ultra tech": "ULTRACEMCO.NS", "ultratech": "ULTRACEMCO.NS", "ultracemco": "ULTRACEMCO.NS",
    "nestle": "NESTLEIND.NS", "nestleind": "NESTLEIND.NS",
    "m&m": "M&M.NS", "mahindra": "M&M.NS", "mahindra and mahindra": "M&M.NS",
    "l&t": "LT.NS", "larsen": "LT.NS", "larsen and toubro": "LT.NS",
    "tech mahindra": "TECHM.NS", "techm": "TECHM.NS",
    "zomato": "ZOMATO.NS",
    "paytm": "PAYTM.NS",
    "nykaa": "NYKAA.NS",
    "adani ports": "ADANIPORTS.NS", "adaniports": "ADANIPORTS.NS",
    "adani green": "ADANIGREEN.NS",
    "adani enterprises": "ADANIENT.NS",
    "dmart": "DMART.NS", "avenue supermarts": "DMART.NS",
    "bajaj auto": "BAJAJ-AUTO.NS",
    "hero motocorp": "HEROMOTOCO.NS", "hero": "HEROMOTOCO.NS",
    "eicher": "EICHERMOT.NS", "royal enfield": "EICHERMOT.NS",
    "dr reddy": "DRREDDY.NS", "drreddys": "DRREDDY.NS",
    "cipla": "CIPLA.NS",
    "divis": "DIVISLAB.NS", "divi's lab": "DIVISLAB.NS",
    "titan": "TITAN.NS",
    "tata consumer": "TATACONSUM.NS",
    "hindalco": "HINDALCO.NS",
    "coal india": "COALINDIA.NS", "coalindia": "COALINDIA.NS",
    "grasim": "GRASIM.NS",
    "bpcl": "BPCL.NS",
    "indusind": "INDUSINDBK.NS", "indusind bank": "INDUSINDBK.NS",
    "britannia": "BRITANNIA.NS",
    "havells": "HAVELLS.NS",
    "pidilite": "PIDILITIND.NS",
    "mankind pharma": "MANKIND.NS",
    "varun beverages": "VBL.NS",
    "dixon tech": "DIXON.NS",
    "cg power": "CGPOWER.NS",
    "irctc": "IRCTC.NS",
    "rail vikas": "RVNL.NS", "rvnl": "RVNL.NS",
    "irfc": "IRFC.NS",
    "hal": "HAL.NS",
    "bhel": "BHEL.NS",
    "bel": "BEL.NS",
    "mrf": "MRF.NS",
    "page industries": "PAGEIND.NS",
    "hindustan unilever": "HINDUNILVR.NS", "hul": "HINDUNILVR.NS",
    "dabur": "DABUR.NS",
    "godrej consumer": "GODREJCP.NS",
    "emami": "EMAMILTD.NS",
    "marico": "MARICO.NS",
    "colgate": "COLPAL.NS",
    "interglobe": "INDIGO.NS", "indigo": "INDIGO.NS",
    "spicejet": "SPICEJET.NS",
    "vedanta": "VEDL.NS",
    "hindzinc": "HINDZINC.NS",
    "nmdc": "NMDC.NS",
    "sail": "SAIL.NS",
    "bank of baroda": "BANKBARODA.NS", "bob": "BANKBARODA.NS",
    "pnb": "PNB.NS", "punjab national": "PNB.NS",
    "canara bank": "CANBK.NS",
    "union bank": "UNIONBANK.NS",
    "federal bank": "FEDERALBNK.NS",
    "idfc first": "IDFCFIRSTB.NS",
    "yes bank": "YESBANK.NS",
    "muthoot finance": "MUTHOOTFIN.NS",
    "bajaj finserv": "BAJAJFINSV.NS",
    "cholafin": "CHOLAFIN.NS",
    "max financial": "MFSL.NS",
    "sbi life": "SBILIFE.NS",
    "hdfc life": "HDFCLIFE.NS",
    "lic": "LICI.NS",
    "pi industries": "PIIND.NS",
    "upl": "UPL.NS",
    "coromandel": "COROMANDEL.NS",
    "astral": "ASTRAL.NS",
    "supreme industries": "SUPREMEIND.NS",
    "polycab": "POLYCAB.NS",
    "persistent": "PERSISTENT.NS",
    "mphasis": "MPHASIS.NS",
    "ltimindtree": "LTIM.NS",
    "coforge": "COFORGE.NS",
    "tata elxsi": "TATAELXSI.NS",
}

# ─────────────────────────────────────────────
#  US / Global lookup table
# ─────────────────────────────────────────────
_US_MAP = {
    "apple": "AAPL", "tesla": "TSLA", "google": "GOOGL", "alphabet": "GOOGL",
    "microsoft": "MSFT", "nvidia": "NVDA", "amazon": "AMZN", "meta": "META",
    "facebook": "META", "netflix": "NFLX", "amd": "AMD",
    "advanced micro": "AMD", "intel": "INTC", "qualcomm": "QCOM",
    "broadcom": "AVGO", "tsmc": "TSM", "samsung": "005930.KS",
    "paypal": "PYPL", "visa": "V", "mastercard": "MA", "american express": "AXP",
    "jpmorgan": "JPM", "bank of america": "BAC", "goldman sachs": "GS",
    "morgan stanley": "MS", "wells fargo": "WFC", "citigroup": "C",
    "johnson & johnson": "JNJ", "pfizer": "PFE", "moderna": "MRNA",
    "abbvie": "ABBV", "eli lilly": "LLY", "merck": "MRK",
    "unitedhealth": "UNH", "cvs": "CVS",
    "walmart": "WMT", "target": "TGT", "costco": "COST", "home depot": "HD",
    "coca cola": "KO", "pepsi": "PEP", "mcdonalds": "MCD", "starbucks": "SBUX",
    "disney": "DIS", "spotify": "SPOT", "twitter": "X", "snap": "SNAP",
    "uber": "UBER", "lyft": "LYFT", "airbnb": "ABNB", "booking": "BKNG",
    "shopify": "SHOP", "salesforce": "CRM", "oracle": "ORCL", "ibm": "IBM",
    "cisco": "CSCO", "adobe": "ADBE", "zoom": "ZM", "palantir": "PLTR",
    "coinbase": "COIN", "robinhood": "HOOD", "block": "SQ", "square": "SQ",
    "exxon": "XOM", "chevron": "CVX", "shell": "SHEL", "bp": "BP",
    "boeing": "BA", "lockheed": "LMT", "raytheon": "RTX",
    "ford": "F", "general motors": "GM", "rivian": "RIVN", "lucid": "LCID",
    "arm": "ARM", "openai": "OPENAI",  # placeholder
    "3m": "MMM", "ge": "GE", "general electric": "GE", "caterpillar": "CAT",
    "deere": "DE", "honeywell": "HON",
    # Indices
    "s&p 500": "^GSPC", "sp500": "^GSPC", "dow jones": "^DJI", "dow": "^DJI",
    "nasdaq": "^IXIC", "nifty": "^NSEI", "sensex": "^BSESN",
}

# ─────────────────────────────────────────────
#  Yahoo Finance search fallback
# ─────────────────────────────────────────────
def _yahoo_search(query: str) -> str | None:
    try:
        url = "https://query2.finance.yahoo.com/v1/finance/search"
        params = {"q": query, "lang": "en-US", "region": "US", "quotesCount": 6,
                  "newsCount": 0, "enableFuzzyQuery": True}
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, params=params, headers=headers, timeout=5)
        data = r.json()
        quotes = data.get("quotes", [])
        if not quotes:
            return None
        # Prefer EQUITY or CRYPTOCURRENCY
        for q in quotes:
            qt = q.get("quoteType", "")
            if qt in ("EQUITY", "CRYPTOCURRENCY", "INDEX", "ETF"):
                return q.get("symbol")
        return quotes[0].get("symbol")
    except Exception:
        return None

# ─────────────────────────────────────────────
#  Main resolver
# ─────────────────────────────────────────────
def resolve_symbol(raw: str) -> str:
    """
    Accepts any human input:
      - Company/crypto name  → correct Yahoo ticker
      - Partial ticker       → correct Yahoo ticker
      - Already valid ticker → returned as-is
    """
    if not raw:
        return raw

    s = raw.strip()

    # Already looks like a ticker (has . or - or ^ or all-caps ≤ 5 chars with no spaces)
    if any(c in s for c in (".", "-", "^")) or (s.isupper() and len(s) <= 6 and " " not in s):
        return s.upper()

    lower = s.lower()

    # 1. Crypto map
    if lower in _CRYPTO_MAP:
        return _CRYPTO_MAP[lower]

    # 2. Indian stocks
    if lower in _INDIAN_MAP:
        return _INDIAN_MAP[lower]

    # 3. US / Global
    if lower in _US_MAP:
        return _US_MAP[lower]

    # 4. Yahoo search fallback
    found = _yahoo_search(s)
    if found:
        return found

    # 5. Last resort – uppercase the input
    return s.upper()

# ─────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────
def is_indian(symbol: str) -> bool:
    return symbol.endswith(".NS") or symbol.endswith(".BO")

def is_crypto(symbol: str) -> bool:
    return "-USD" in symbol or "-BTC" in symbol or "-ETH" in symbol

# ─────────────────────────────────────────────
#  Core data functions
# ─────────────────────────────────────────────
def get_stock_info(symbol: str) -> dict | None:
    def _fetch():
        try:
            stock = yf.Ticker(symbol)
            info = stock.info

            price = (info.get("currentPrice")
                     or info.get("regularMarketPrice")
                     or info.get("previousClose"))
            if price is None:
                return None

            return {
                "name":            info.get("longName") or info.get("shortName", symbol),
                "symbol":          symbol.upper(),
                "price":           price,
                "high":            info.get("dayHigh", 0) or 0,
                "low":             info.get("dayLow", 0) or 0,
                "open":            info.get("open", 0) or 0,
                "prev_close":      info.get("previousClose", 0) or 0,
                "volume":          info.get("volume", 0) or 0,
                "avg_volume":      info.get("averageVolume", 0) or 0,
                "marketCap":       info.get("marketCap", 0) or 0,
                "pe_ratio":        info.get("trailingPE", "N/A"),
                "eps":             info.get("trailingEps", "N/A"),
                "beta":            info.get("beta", "N/A"),
                "52w_high":        info.get("fiftyTwoWeekHigh", "N/A"),
                "52w_low":         info.get("fiftyTwoWeekLow", "N/A"),
                "div_yield":       info.get("dividendYield", 0) or 0,
                "sector":          info.get("sector", "N/A"),
                "industry":        info.get("industry", "N/A"),
                "country":         info.get("country", "N/A"),
                "exchange":        info.get("exchange", "N/A"),
                "currency":        info.get("currency", "USD"),
                "website":         info.get("website", ""),
                "description":     info.get("longBusinessSummary", ""),
                "target_high":     info.get("targetHighPrice", "N/A"),
                "target_low":      info.get("targetLowPrice", "N/A"),
                "target_mean":     info.get("targetMeanPrice", "N/A"),
                "recommendation":  info.get("recommendationKey", "N/A"),
                "analyst_count":   info.get("numberOfAnalystOpinions", "N/A"),
                "profit_margin":   info.get("profitMargins", "N/A"),
                "revenue_growth":  info.get("revenueGrowth", "N/A"),
                "debt_to_equity":  info.get("debtToEquity", "N/A"),
                "roe":             info.get("returnOnEquity", "N/A"),
                "free_cashflow":   info.get("freeCashflow", "N/A"),
            }
        except Exception as e:
            print(f"Error fetching info for {symbol}: {e}")
            return None

    return _cached(f"info_{symbol}", _fetch)


def get_history(symbol: str, period: str = "6mo") -> pd.DataFrame:
    def _fetch():
        try:
            stock = yf.Ticker(symbol)
            df = stock.history(period=period)
            if df.index.tz is not None:
                df.index = df.index.tz_localize(None)
            return df
        except Exception as e:
            print(f"Error fetching history for {symbol}: {e}")
            return pd.DataFrame()

    return _cached(f"hist_{symbol}_{period}", _fetch)


def search_stocks(query: str) -> str | None:
    """Quick name-to-ticker lookup (used for display/suggestions)."""
    return _yahoo_search(query)
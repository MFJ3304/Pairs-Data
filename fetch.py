import time
import yfinance as yf
import pandas as pd

core = ["PEP", "KO", "CVX", "XOM", "MA", "V"]
extra = ["HD", "LOW", "UPS", "FDX", "GOOGL", "GOOG",
         "SHEL", "BP", "JPM", "BAC", "GS", "MS",
         "MCD", "YUM", "PG", "CL", "CAT", "DE"]
tickers = core + extra

# --- Prices ---
data = yf.download(tickers, period="3y", auto_adjust=True, progress=False)["Close"]

# Retry any stock that came back empty, one at a time
for t in tickers:
    if t not in data.columns or data[t].isna().all():
        time.sleep(2)
        one = yf.download(t, period="3y", auto_adjust=True, progress=False)["Close"]
        if isinstance(one, pd.DataFrame):
            one = one.squeeze("columns")
        data[t] = one

missing = [t for t in tickers if data[t].isna().all()]
if missing:
    print(f"Skipping (no data): {missing}")
if any(t in missing for t in core):
    raise SystemExit("A core stock is missing, not saving")

keep = [t for t in tickers if t not in missing]
data = data[keep].dropna().round(4)

if len(data) < 500:
    raise SystemExit("Too little data downloaded, not saving")

data.index.name = "date"
data.to_csv("prices.csv")
print(f"Saved {len(data)} days x {len(keep)} stocks, last date {data.index[-1].date()}")

# --- Earnings dates (past + upcoming) ---
rows = []
for t in keep:
    stock = yf.Ticker(t)
    try:
        past = stock.get_earnings_dates(limit=16)
        for ts in past.index:
            rows.append((t, ts.date().isoformat()))
    except Exception as e:
        print(f"Earnings history failed for {t}: {e}")
    try:
        cal = stock.calendar
        for dt in cal.get("Earnings Date", []):
            rows.append((t, str(dt)))
    except Exception as e:
        print(f"Upcoming earnings failed for {t}: {e}")

if rows:
    e = pd.DataFrame(rows, columns=["ticker", "earnings_date"])
    e = e.drop_duplicates().sort_values(["ticker", "earnings_date"])
    e.to_csv("earnings.csv", index=False)
    print(f"Saved {len(e)} earnings dates")
else:
    print("No earnings dates found, keeping the old earnings.csv")

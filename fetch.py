import yfinance as yf
import pandas as pd

tickers = ["PEP", "KO", "CVX", "XOM", "MA", "V",
           "HD", "LOW", "UPS", "FDX", "GOOGL", "GOOG",
           "SHEL", "BP", "JPM", "BAC", "GS", "MS",
           "MCD", "YUM", "PG", "CL", "CAT", "DE"]

# --- Prices ---
data = yf.download(tickers, period="3y", auto_adjust=True, progress=False)["Close"]
data = data[tickers].dropna().round(4)

if len(data) < 500:
    raise SystemExit("Too little data downloaded, not saving")

data.index.name = "date"
data.to_csv("prices.csv")
print(f"Saved {len(data)} days, last date {data.index[-1].date()}")

# --- Earnings dates (past + upcoming) ---
rows = []
for t in tickers:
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

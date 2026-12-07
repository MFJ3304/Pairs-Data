import yfinance as yf

tickers = ["PEP", "KO", "CVX", "XOM", "MA", "V"]
data = yf.download(tickers, period="3y", auto_adjust=True, progress=False)["Close"]
data = data[tickers].dropna().round(4)

if len(data) < 500:
    raise SystemExit("Too little data downloaded, not saving")

data.index.name = "date"
data.to_csv("prices.csv")
print(f"Saved {len(data)} days, last date {data.index[-1].date()}")

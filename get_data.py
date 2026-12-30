# ติดตั้งครั้งแรก:  pip install yfinance pandas
# รัน:  python get_data.py   จะได้ไฟล์ scan_data.csv
import pandas as pd
import yfinance as yf

# แก้รายชื่อหุ้นตรงนี้ (หุ้นไทยเติม .BK)
SYMBOLS = ["PTT.BK", "AOT.BK", "CPALL.BK", "ADVANC.BK", "KBANK.BK",
           "AAPL", "MSFT", "NVDA", "GOOGL", "AMZN"]

def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()

rows = []
for sym in SYMBOLS:
    try:
        t = yf.Ticker(sym)
        h = t.history(period="1y").dropna(subset=["Close"])
        if len(h) < 60:
            print("ข้อมูลไม่พอ:", sym)
            continue
        c, v = h["Close"], h["Volume"]
        d = c.diff()
        up = d.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
        down = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
        rsi = 100 - 100 / (1 + up / down)
        macd = ema(c, 12) - ema(c, 26)
        try:
            info = t.info
        except Exception:
            info = {}
        dy = info.get("trailingAnnualDividendYield")
        rows.append({
            "symbol": sym,
            "market": "TH" if sym.endswith(".BK") else "US",
            "date": h.index[-1].date(),
            "close": round(c.iloc[-1], 2),
            "ema20": round(ema(c, 20).iloc[-1], 2),
            "ema50": round(ema(c, 50).iloc[-1], 2),
            "rsi": round(rsi.iloc[-1], 1),
            "macd": round(macd.iloc[-1], 3),
            "signal": round(ema(macd, 9).iloc[-1], 3),
            "vol_ratio": round(v.iloc[-1] / v.iloc[-21:-1].mean(), 2),
            "breakout": int(c.iloc[-1] > h["High"].iloc[-21:-1].max()),
            "pe": info.get("trailingPE"),
            "pbv": info.get("priceToBook"),
            "yield": None if dy is None else round(dy * 100, 2),
        })
        print("OK", sym)
    except Exception as e:
        print("ผิดพลาด", sym, e)

pd.DataFrame(rows).to_csv("scan_data.csv", index=False)
print("บันทึก", len(rows), "ตัว")

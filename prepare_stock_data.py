import re
from pathlib import Path
import pandas as pd
import numpy as np

RAW = "stock_market.csv"
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)
SCR = OUT / "screenshots"
SCR.mkdir(exist_ok=True)

# ----- Helpers -----
def to_snake(s):
    s = str(s).strip()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^0-9a-zA-Z_]", "", s)
    return s.lower()

MISSING = {"", "na", "n/a", "null", "-", "none", "nan", "NA", "NaN"}

def normalize_missing(x):
    if isinstance(x, str) and x.strip() in MISSING:
        return np.nan
    return x

def parse_validated(x):
    if pd.isna(x): return pd.NA
    v = str(x).strip().lower()
    if v in {"y","yes","true","1"}: return True
    if v in {"n","no","false","0"}: return False
    return pd.NA

# ----- Load raw CSV -----
print("Loading", RAW)
df = pd.read_csv(RAW, dtype=str, keep_default_na=False, quotechar='"', skipinitialspace=True)

# ----- Normalize headers -----
df.columns = [to_snake(c) for c in df.columns]

# ----- Trim whitespace in values and normalize missing tokens -----
df = df.applymap(lambda v: v.strip() if isinstance(v, str) else v)
df = df.applymap(normalize_missing)

# ----- Parse dates -----
if 'trade_date' in df.columns:
    # file uses mm/dd/YYYY in the sample; try that first, then fallback
    df['trade_date'] = pd.to_datetime(df['trade_date'], format="%m/%d/%Y", errors='coerce')
else:
    raise KeyError("Expected 'Trade Date' column (becomes trade_date).")

# ----- Ticker normalization -----
if 'ticker' in df.columns:
    df['ticker'] = df['ticker'].astype(str).str.strip().replace({'nan': None})
    df.loc[df['ticker'].isin([None, 'None', '']), 'ticker'] = np.nan
    df['ticker'] = df['ticker'].str.upper()

# ----- Numeric conversions -----
for col in ('open_price', 'close_price'):
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

if 'volume' in df.columns:
    df['volume'] = pd.to_numeric(df['volume'], errors='coerce').astype('Int64')

# ----- Sector / currency / exchange / notes cleanup -----
for c in ('sector','currency','exchange','notes'):
    if c in df.columns:
        df[c] = df[c].astype(str).str.strip().replace({'nan': None})
        if c == 'sector':
            df[c] = df[c].where(df[c].isna(), df[c].str.title())

# ----- Validated -> boolean-ish -----
if 'validated' in df.columns:
    df['validated'] = df['validated'].apply(parse_validated).astype('boolean')

# ----- Drop rows missing both trade_date and ticker -----
df = df[~(df['trade_date'].isna() & df['ticker'].isna())].copy()

# ----- Deduplicate -----
# Prefer dedupe by (trade_date, ticker, close_price, volume) if available otherwise full row
dedupe_cols = [c for c in ('trade_date','ticker','close_price','volume') if c in df.columns]
if dedupe_cols:
    df = df.drop_duplicates(subset=dedupe_cols)
else:
    df = df.drop_duplicates()

# ----- Enforce final types -----
# trade_date: datetime; ticker, sector: string; validated: boolean; numeric columns already set
for s in ('ticker','sector','currency','exchange','notes'):
    if s in df.columns:
        df[s] = df[s].astype('string')

# ----- Save cleaned outputs -----
clean_csv = OUT / "cleaned.csv"
df.to_csv(clean_csv, index=False, date_format="%Y-%m-%d")
print("Wrote cleaned CSV:", clean_csv)

clean_parquet = OUT / "cleaned.parquet"
try:
    df.to_parquet(clean_parquet, index=False)
    print("Wrote cleaned Parquet:", clean_parquet)
except Exception as e:
    print("Could not write parquet (install pyarrow/fastparquet). CSV saved as fallback.")
    clean_parquet = None

# ----- Aggregation 1: daily average close by ticker -----
agg1 = (df.dropna(subset=['close_price'])
          .groupby(['trade_date','ticker'], as_index=False)
          .agg(daily_avg_close=('close_price','mean'),
               data_points=('close_price','size')))
agg1_path = OUT / "agg_daily_avg_close_by_ticker.parquet"
agg1.to_csv(OUT / "agg_daily_avg_close_by_ticker.csv", index=False, date_format="%Y-%m-%d")
try: agg1.to_parquet(agg1_path, index=False)
except: pass
print("Wrote agg1:", agg1_path)

# ----- Aggregation 2: avg volume by sector -----
agg2 = (df.dropna(subset=['volume','sector'])
          .groupby('sector', as_index=False)
          .agg(avg_volume=('volume','mean'),
               median_volume=('volume','median'),
               rows=('volume','size')))
agg2_path = OUT / "agg_avg_volume_by_sector.parquet"
agg2.to_csv(OUT / "agg_avg_volume_by_sector.csv", index=False)
try: agg2.to_parquet(agg2_path, index=False)
except: pass
print("Wrote agg2:", agg2_path)

# ----- Aggregation 3: simple daily return by ticker (pct change of close) -----
df_sorted = df.sort_values(['ticker','trade_date'])
df_sorted['prev_close'] = df_sorted.groupby('ticker')['close_price'].shift(1)
df_sorted['daily_return'] = (df_sorted['close_price'] - df_sorted['prev_close']) / df_sorted['prev_close']
agg3 = df_sorted[['trade_date','ticker','close_price','prev_close','daily_return']].dropna(subset=['daily_return'])
agg3_path = OUT / "agg_daily_return_by_ticker.parquet"
agg3.to_csv(OUT / "agg_daily_return_by_ticker.csv", index=False, date_format="%Y-%m-%d")
try: agg3.to_parquet(agg3_path, index=False)
except: pass
print("Wrote agg3:", agg3_path)

print("All done. Outputs are in the 'outputs' folder.")

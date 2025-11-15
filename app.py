import streamlit as st
import pandas as pd
from pathlib import Path

OUT = Path("outputs")
st.set_page_config(layout="wide", page_title="Stock Market Explorer")

st.title("Stock Market Explorer — Cleaned data & Aggregations")

# --- Load cleaned data (parquet preferred) ---
if (OUT / "cleaned.parquet").exists():
    df = pd.read_parquet(OUT / "cleaned.parquet")
else:
    df = pd.read_csv(OUT / "cleaned.csv", parse_dates=["trade_date"])

st.sidebar.header("Filters")
min_date = df['trade_date'].min()
max_date = df['trade_date'].max()
date_range = st.sidebar.date_input("Date range", [min_date, max_date])

tickers = sorted(df['ticker'].dropna().unique())
selected_tickers = st.sidebar.multiselect("Tickers", tickers, default=tickers[:5])

sectors = sorted(df['sector'].dropna().unique())
selected_sectors = st.sidebar.multiselect("Sectors", sectors, default=sectors[:5])

# Apply filters
filtered = df.copy()
if selected_tickers:
    filtered = filtered[filtered['ticker'].isin(selected_tickers)]
if selected_sectors:
    filtered = filtered[filtered['sector'].isin(selected_sectors)]
if date_range:
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered = filtered[(filtered['trade_date'] >= start) & (filtered['trade_date'] <= end)]

st.write("### Filtered data sample")
st.dataframe(filtered.head(20))

# --- Chart 1: daily average close by ticker (from agg file if available) ---
agg1_path = OUT / "agg_daily_avg_close_by_ticker.csv"
if agg1_path.exists():
    agg1 = pd.read_csv(agg1_path, parse_dates=['trade_date'])
    # show selected tickers
    agg1_sel = agg1[agg1['ticker'].isin(selected_tickers)] if selected_tickers else agg1
    st.write("### Daily average close (selected tickers)")
    if not agg1_sel.empty:
        df_plot = agg1_sel.pivot(index='trade_date', columns='ticker', values='daily_avg_close').sort_index()
        st.line_chart(df_plot)
    else:
        st.info("No data in selection for agg1.")
else:
    st.info("Run prepare_stock_data.py to generate aggregate files.")

# --- Chart 2: average volume by sector (bar chart) ---
agg2_path = OUT / "agg_avg_volume_by_sector.csv"
if agg2_path.exists():
    agg2 = pd.read_csv(agg2_path)
    st.write("### Average volume by sector")
    st.bar_chart(agg2.set_index('sector')['avg_volume'])
else:
    st.info("Run prepare_stock_data.py to generate aggregate files.")

# --- Chart 3: daily return time series for a selected ticker ---
agg3_path = OUT / "agg_daily_return_by_ticker.csv"
if agg3_path.exists():
    agg3 = pd.read_csv(agg3_path, parse_dates=['trade_date'])
    ticker_choice = st.sidebar.selectbox("Daily-return ticker (for volatility/return)", options=sorted(agg3['ticker'].unique()))
    if ticker_choice:
        tr = agg3[agg3['ticker'] == ticker_choice].set_index('trade_date').sort_index()
        st.write(f"### Daily returns — {ticker_choice}")
        st.line_chart(tr['daily_return'])
else:
    st.info("Run prepare_stock_data.py to generate aggregate files.")

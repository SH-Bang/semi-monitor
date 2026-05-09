# Semi Monitor App

Semiconductor sector monitoring app for tracking memory semiconductor prices, semiconductor indices, company performance signals, and generating periodic Telegram messages with Buy / Hold / Reduce / Sell views.

## Goal

Build a scheduled monitoring system that:

1. Collects semiconductor market data on a fixed schedule.
2. Tracks memory price indicators, semiconductor indices, and key company stocks.
3. Calculates cycle, overheating, lag-correlation, and signal scores.
4. Generates charts and concise investment views.
5. Sends Telegram messages with text summary and charts.

## Recommended MVP Stack

* Python 3.10+
* DuckDB + Parquet for local storage
* pandas for MVP processing
* yfinance for public market data
* manual CSV input for memory price data first
* matplotlib / plotly for charts
* Streamlit dashboard later
* Telegram Bot API later
* Windows Task Scheduler or GitHub Actions for scheduling

## Local Setup

```bash
git clone https://github.com/SH-Bang/semi-monitor.git
cd semi-monitor
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

## Run Phase 1 Update

```bash
python scripts/run_daily_monitor.py
```

The daily monitor script loads memory pricing from `MEMORY_PRICE_CSV`, downloads daily OHLCV data for `MARKET_TICKERS` with yfinance, and idempotently upserts rows into DuckDB at `DUCKDB_PATH`. If `data/raw/memory_prices.csv` is not present, the Phase 1 pipeline falls back to `data/raw/memory_prices_sample.csv`.

## Data Input

Memory price data should initially be stored at:

```text
data/raw/memory_prices.csv
```

Expected columns:

```text
date,dram_contract,dram_spot,nand_contract,nand_spot,hbm_index
```

Use month-end or quarter-start dates consistently.

## Disclaimer

This project is for personal decision support and monitoring. It does not provide guaranteed investment results or financial advice.

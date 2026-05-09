# Architecture

## Objective

Build a semiconductor monitoring and alerting system that periodically evaluates semiconductor sector conditions and sends an investment-support message through Telegram.

## Phase 1 Core Data Flow

```text
Manual memory CSV + yfinance market prices
        |
        v
Data pipeline normalization
        |
        v
DuckDB tables: memory_prices, market_prices
        |
        v
Scheduled daily update script
```

## Phase 1 Scope

- Load manually maintained memory pricing CSV.
- Fetch daily OHLCV for SOXX, SMH, NVDA, MU, AMD, and TSM with yfinance.
- Store normalized raw data in DuckDB.
- Keep scheduled jobs idempotent by replacing rows on natural keys.
- Add unit tests that do not call live network services.

## DuckDB Tables

`memory_prices` is keyed by `date` and stores DRAM contract, DRAM spot, NAND contract, NAND spot, and HBM index fields.

`market_prices` is keyed by `(date, ticker)` and stores adjusted OHLCV rows downloaded through yfinance.

## Scheduling Options

### Windows Task Scheduler

Run:

```bash
python scripts/run_daily_monitor.py
```

Recommended schedule:

- Daily after US market close
- Weekly deeper summary every Saturday morning Korea time

### GitHub Actions

Can be added later, but local Windows scheduling is simpler for private data and local CSV files.

## Data Caveat

Memory contract/spot pricing data may be paid or restricted. For MVP, memory price data should be manually maintained in `data/raw/memory_prices.csv`. Automated ingestion can be added later only from licensed sources or user-provided files.

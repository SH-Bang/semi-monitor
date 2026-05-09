from __future__ import annotations

from datetime import date
import pandas as pd
import yfinance as yf

DEFAULT_MARKET_TICKERS = ["SOXX", "SMH", "NVDA", "MU", "AMD", "TSM"]
MARKET_DATA_COLUMNS = ["date", "ticker", "open", "high", "low", "close", "volume"]


def download_market_data(
    tickers: list[str],
    start: str = "2016-01-01",
    end: str | None = None,
) -> pd.DataFrame:
    if not tickers:
        raise ValueError("tickers must not be empty")

    normalized_tickers = [ticker.strip().upper() for ticker in tickers if ticker.strip()]
    if not normalized_tickers:
        raise ValueError("tickers must not be empty")

    raw = yf.download(
        tickers=normalized_tickers,
        start=start,
        end=end or date.today().isoformat(),
        auto_adjust=True,
        progress=False,
        group_by="ticker",
    )

    frames: list[pd.DataFrame] = []
    for ticker in normalized_tickers:
        if len(normalized_tickers) == 1:
            sub = raw.copy()
        else:
            if ticker not in raw.columns.get_level_values(0):
                continue
            sub = raw[ticker].copy()
        sub = sub.reset_index()
        sub.columns = [str(c).lower().replace(" ", "_") for c in sub.columns]
        sub["ticker"] = ticker
        frames.append(sub)

    if not frames:
        raise RuntimeError("No market data was downloaded")

    return normalize_market_data(pd.concat(frames, ignore_index=True), normalized_tickers)


def normalize_market_data(df: pd.DataFrame, expected_tickers: list[str] | None = None) -> pd.DataFrame:
    missing = [column for column in MARKET_DATA_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required market data columns: {missing}")

    out = df[MARKET_DATA_COLUMNS].copy()
    out["ticker"] = out["ticker"].astype(str).str.upper()
    out["date"] = pd.to_datetime(out["date"]).dt.date
    out = out.dropna(subset=["date", "ticker", "close"])
    out = out.sort_values(["ticker", "date"]).drop_duplicates(["date", "ticker"], keep="last")

    if expected_tickers:
        expected = {ticker.strip().upper() for ticker in expected_tickers if ticker.strip()}
        found = set(out["ticker"].unique())
        missing_tickers = sorted(expected - found)
        if missing_tickers:
            raise ValueError(f"Missing market data rows for tickers: {missing_tickers}")

    return out.reset_index(drop=True)

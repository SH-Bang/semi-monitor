import pandas as pd
import pytest

from data_pipeline.market_data import normalize_market_data


def test_normalize_market_data_requires_expected_tickers():
    df = pd.DataFrame(
        {
            "date": ["2026-01-02"],
            "ticker": ["SOXX"],
            "open": [100.0],
            "high": [105.0],
            "low": [99.0],
            "close": [104.0],
            "volume": [1000],
        }
    )

    with pytest.raises(ValueError, match="Missing market data rows"):
        normalize_market_data(df, expected_tickers=["SOXX", "SMH"])


def test_normalize_market_data_deduplicates_by_ticker_and_date():
    df = pd.DataFrame(
        {
            "date": ["2026-01-02", "2026-01-02"],
            "ticker": ["soxx", "SOXX"],
            "open": [100.0, 101.0],
            "high": [105.0, 106.0],
            "low": [99.0, 100.0],
            "close": [104.0, 105.0],
            "volume": [1000, 1200],
        }
    )

    out = normalize_market_data(df, expected_tickers=["SOXX"])

    assert len(out) == 1
    assert out.loc[0, "ticker"] == "SOXX"
    assert out.loc[0, "close"] == 105.0

import pandas as pd

from data_pipeline.settings import PipelineSettings
from data_pipeline.storage import connect, load_market_prices_table, load_memory_prices_table
from data_pipeline.update import run_daily_update


def test_run_daily_update_loads_memory_and_market_data(monkeypatch, tmp_path):
    memory_csv = tmp_path / "memory.csv"
    pd.DataFrame(
        {
            "date": ["2026-01-01"],
            "dram_contract": [100.0],
            "dram_spot": [105.0],
            "nand_contract": [90.0],
            "nand_spot": [95.0],
            "hbm_index": [120.0],
        }
    ).to_csv(memory_csv, index=False)

    def fake_download_market_data(tickers: list[str], start: str):
        return pd.DataFrame(
            {
                "date": [pd.Timestamp("2026-01-02").date(), pd.Timestamp("2026-01-02").date()],
                "ticker": ["SOXX", "SMH"],
                "open": [100.0, 50.0],
                "high": [105.0, 55.0],
                "low": [99.0, 49.0],
                "close": [104.0, 54.0],
                "volume": [1000.0, 2000.0],
            }
        )

    monkeypatch.setattr("data_pipeline.update.download_market_data", fake_download_market_data)
    settings = PipelineSettings(
        database_path=tmp_path / "monitor.duckdb",
        memory_price_csv=memory_csv,
        market_tickers=["SOXX", "SMH"],
        market_start="2026-01-01",
    )

    result = run_daily_update(settings)

    with connect(settings.database_path) as connection:
        memory = load_memory_prices_table(connection)
        market = load_market_prices_table(connection)

    assert result.memory_rows == 1
    assert result.market_rows == 2
    assert len(memory) == 1
    assert set(market["ticker"]) == {"SOXX", "SMH"}

import pandas as pd

from data_pipeline.storage import (
    connect,
    load_market_prices_table,
    load_memory_prices_table,
    upsert_market_prices,
    upsert_memory_prices,
)


def test_duckdb_upserts_are_idempotent(tmp_path):
    db_path = tmp_path / "monitor.duckdb"
    memory = pd.DataFrame(
        {
            "date": [pd.Timestamp("2026-01-01").date()],
            "dram_contract": [100.0],
            "dram_spot": [105.0],
            "nand_contract": [90.0],
            "nand_spot": [95.0],
            "hbm_index": [120.0],
        }
    )
    market = pd.DataFrame(
        {
            "date": [pd.Timestamp("2026-01-02").date()],
            "ticker": ["SOXX"],
            "open": [100.0],
            "high": [105.0],
            "low": [99.0],
            "close": [104.0],
            "volume": [1000.0],
        }
    )

    with connect(db_path) as connection:
        upsert_memory_prices(connection, memory)
        upsert_memory_prices(connection, memory.assign(dram_contract=101.0))
        upsert_market_prices(connection, market)
        upsert_market_prices(connection, market.assign(close=106.0))

        stored_memory = load_memory_prices_table(connection)
        stored_market = load_market_prices_table(connection)

    assert len(stored_memory) == 1
    assert stored_memory.loc[0, "dram_contract"] == 101.0
    assert len(stored_market) == 1
    assert stored_market.loc[0, "close"] == 106.0

import pandas as pd
import pytest
from data_pipeline.memory_prices import load_memory_prices


def test_load_memory_prices(tmp_path):
    p = tmp_path / "memory.csv"
    pd.DataFrame({
        "date": ["2026-01-01"],
        "dram_contract": [100],
        "dram_spot": [110],
        "nand_contract": [90],
        "nand_spot": [95],
        "hbm_index": [120],
    }).to_csv(p, index=False)
    df = load_memory_prices(p)
    assert list(df.columns) == ["date", "dram_contract", "dram_spot", "nand_contract", "nand_spot", "hbm_index"]


def test_missing_columns(tmp_path):
    p = tmp_path / "bad.csv"
    pd.DataFrame({"date": ["2026-01-01"]}).to_csv(p, index=False)
    with pytest.raises(ValueError):
        load_memory_prices(p)

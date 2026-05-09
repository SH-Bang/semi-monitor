from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from data_pipeline.market_data import DEFAULT_MARKET_TICKERS
from data_pipeline.storage import DEFAULT_DATABASE_PATH

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MEMORY_CSV = REPO_ROOT / "data" / "raw" / "memory_prices.csv"
SAMPLE_MEMORY_CSV = REPO_ROOT / "data" / "raw" / "memory_prices_sample.csv"


@dataclass(frozen=True)
class PipelineSettings:
    database_path: Path
    memory_price_csv: Path
    market_tickers: list[str]
    market_start: str


def resolve_path(value: str | Path) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return REPO_ROOT / path


def load_pipeline_settings() -> PipelineSettings:
    load_dotenv()

    tickers_raw = os.getenv("MARKET_TICKERS", ",".join(DEFAULT_MARKET_TICKERS))
    tickers = [ticker.strip().upper() for ticker in tickers_raw.split(",") if ticker.strip()]

    memory_csv = resolve_path(os.getenv("MEMORY_PRICE_CSV", str(DEFAULT_MEMORY_CSV)))
    if not memory_csv.exists() and SAMPLE_MEMORY_CSV.exists():
        memory_csv = SAMPLE_MEMORY_CSV

    return PipelineSettings(
        database_path=resolve_path(os.getenv("DUCKDB_PATH", str(DEFAULT_DATABASE_PATH))),
        memory_price_csv=memory_csv,
        market_tickers=tickers,
        market_start=os.getenv("MARKET_START_DATE", "2016-01-01"),
    )

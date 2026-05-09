from __future__ import annotations

from dataclasses import dataclass

from data_pipeline.market_data import download_market_data
from data_pipeline.memory_prices import load_memory_prices
from data_pipeline.settings import PipelineSettings, load_pipeline_settings
from data_pipeline.storage import connect, initialize_database, upsert_market_prices, upsert_memory_prices


@dataclass(frozen=True)
class UpdateResult:
    database_path: str
    memory_rows: int
    market_rows: int
    tickers: list[str]


def run_daily_update(settings: PipelineSettings | None = None) -> UpdateResult:
    pipeline_settings = settings or load_pipeline_settings()

    memory_prices = load_memory_prices(pipeline_settings.memory_price_csv)
    market_prices = download_market_data(
        tickers=pipeline_settings.market_tickers,
        start=pipeline_settings.market_start,
    )

    with connect(pipeline_settings.database_path) as connection:
        initialize_database(connection)
        memory_rows = upsert_memory_prices(connection, memory_prices)
        market_rows = upsert_market_prices(connection, market_prices)

    return UpdateResult(
        database_path=str(pipeline_settings.database_path),
        memory_rows=memory_rows,
        market_rows=market_rows,
        tickers=pipeline_settings.market_tickers,
    )

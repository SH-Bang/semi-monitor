from pathlib import Path
import pandas as pd
import duckdb

DEFAULT_DATABASE_PATH = Path("storage/semi_monitor.duckdb")


def connect(database_path: str | Path = DEFAULT_DATABASE_PATH) -> duckdb.DuckDBPyConnection:
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(path))


def initialize_database(connection: duckdb.DuckDBPyConnection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS memory_prices (
            date DATE PRIMARY KEY,
            dram_contract DOUBLE,
            dram_spot DOUBLE,
            nand_contract DOUBLE,
            nand_spot DOUBLE,
            hbm_index DOUBLE,
            updated_at TIMESTAMP DEFAULT current_timestamp
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS market_prices (
            date DATE,
            ticker VARCHAR,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE,
            volume DOUBLE,
            updated_at TIMESTAMP DEFAULT current_timestamp,
            PRIMARY KEY (date, ticker)
        )
        """
    )


def upsert_memory_prices(connection: duckdb.DuckDBPyConnection, df: pd.DataFrame) -> int:
    if df.empty:
        return 0

    initialize_database(connection)
    payload = df.copy()
    connection.register("memory_prices_payload", payload)
    connection.execute(
        """
        BEGIN TRANSACTION;
        DELETE FROM memory_prices
        USING memory_prices_payload
        WHERE memory_prices.date = memory_prices_payload.date;
        INSERT INTO memory_prices (
            date, dram_contract, dram_spot, nand_contract, nand_spot, hbm_index, updated_at
        )
        SELECT
            date, dram_contract, dram_spot, nand_contract, nand_spot, hbm_index, current_timestamp
        FROM memory_prices_payload;
        COMMIT;
        """
    )
    connection.unregister("memory_prices_payload")
    return len(payload)


def upsert_market_prices(connection: duckdb.DuckDBPyConnection, df: pd.DataFrame) -> int:
    if df.empty:
        return 0

    initialize_database(connection)
    payload = df.copy()
    connection.register("market_prices_payload", payload)
    connection.execute(
        """
        BEGIN TRANSACTION;
        DELETE FROM market_prices
        USING market_prices_payload
        WHERE market_prices.date = market_prices_payload.date
          AND market_prices.ticker = market_prices_payload.ticker;
        INSERT INTO market_prices (
            date, ticker, open, high, low, close, volume, updated_at
        )
        SELECT
            date, ticker, open, high, low, close, volume, current_timestamp
        FROM market_prices_payload;
        COMMIT;
        """
    )
    connection.unregister("market_prices_payload")
    return len(payload)


def load_memory_prices_table(connection: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    initialize_database(connection)
    return connection.execute("SELECT * FROM memory_prices ORDER BY date").fetchdf()


def load_market_prices_table(connection: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    initialize_database(connection)
    return connection.execute("SELECT * FROM market_prices ORDER BY ticker, date").fetchdf()


def save_parquet(df: pd.DataFrame, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)


def load_parquet(path: str | Path) -> pd.DataFrame:
    return pd.read_parquet(Path(path))

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from data_pipeline.update import run_daily_update


def format_update_summary(memory_rows: int, market_rows: int, tickers: list[str], database_path: str) -> str:
    return (
        "Daily semiconductor monitor update complete.\n"
        f"Memory rows loaded: {memory_rows}\n"
        f"Market rows loaded: {market_rows}\n"
        f"Tickers: {', '.join(tickers)}\n"
        f"DuckDB: {database_path}"
    )


def main() -> None:
    result = run_daily_update()
    print(format_update_summary(result.memory_rows, result.market_rows, result.tickers, result.database_path))


if __name__ == "__main__":
    main()

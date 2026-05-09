from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = [
    "date",
    "dram_contract",
    "dram_spot",
    "nand_contract",
    "nand_spot",
    "hbm_index",
]


def load_memory_prices(csv_path: str | Path) -> pd.DataFrame:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Memory price CSV not found: {path}")

    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required memory price columns: {missing}")

    df = df[REQUIRED_COLUMNS].copy()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df = df.sort_values("date").drop_duplicates("date", keep="last")
    return df.reset_index(drop=True)

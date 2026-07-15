"""
Load a downloaded sports CSV into a local SQLite database.

Adjust TABLE_NAME below to match whatever dataset you actually downloaded
(see data/README.md).
"""

import sqlite3
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parent / "raw"
DB_PATH = Path(__file__).resolve().parent.parent / "sports.db"

TABLE_NAME = "matches"  # TODO: rename to match your dataset, e.g. "results"


def find_csv() -> Path:
    csvs = list(RAW_DIR.glob("*.csv"))
    if not csvs:
        raise FileNotFoundError(
            f"No CSV found in {RAW_DIR}. Download a dataset (see data/README.md) first."
        )
    return csvs[0]


def main():
    csv_path = find_csv()
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} rows from {csv_path.name}")
    print("Columns:", list(df.columns))

    conn = sqlite3.connect(DB_PATH)
    df.to_sql(TABLE_NAME, conn, if_exists="replace", index=False)
    conn.close()
    print(f"Loaded into {DB_PATH} as table '{TABLE_NAME}'")
    print(
        "\nNext: open src/agent_graph.py and update SCHEMA_DESCRIPTION to list "
        "these exact column names, so the agent writes correct SQL against them."
    )


if __name__ == "__main__":
    main()

"""
Tools the agent can call: safe read-only SQL execution, and simple charting.
"""

import re
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DB_PATH = Path(__file__).resolve().parent.parent / "sports.db"
CHART_DIR = Path(__file__).resolve().parent.parent / "charts"

# Only allow read-only queries -- an agent that can write arbitrary SQL
# against a real database is a real risk, even in a portfolio project.
DISALLOWED = re.compile(r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH)\b", re.IGNORECASE)


class SQLExecutionError(Exception):
    pass


def run_sql_query(query: str) -> pd.DataFrame:
    if DISALLOWED.search(query):
        raise SQLExecutionError("Only read-only SELECT queries are allowed.")
    if not query.strip().upper().startswith("SELECT"):
        raise SQLExecutionError("Query must start with SELECT.")

    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(query, conn)
    except Exception as e:
        raise SQLExecutionError(str(e)) from e
    finally:
        conn.close()
    return df


def generate_chart(df: pd.DataFrame, x: str, y: str, chart_type: str = "bar", title: str = "") -> str:
    CHART_DIR.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    if chart_type == "bar":
        ax.bar(df[x].astype(str), df[y])
    else:
        ax.plot(df[x], df[y])
    ax.set_title(title)
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    out_path = CHART_DIR / "latest_chart.png"
    fig.savefig(out_path)
    plt.close(fig)
    return str(out_path)

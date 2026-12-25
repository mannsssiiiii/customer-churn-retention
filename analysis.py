"""Run all SQL queries: python analysis.py"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent


def run():
    df = pd.read_csv(HERE / "telco_churn.csv")
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)  # blank for new customers
    con = sqlite3.connect(":memory:")
    df.to_sql("customers", con, index=False)
    parts = re.split(r"-- name: (.+)\n", (HERE / "queries.sql").read_text())[1:]
    return {name: pd.read_sql(sql, con) for name, sql in zip(parts[::2], parts[1::2])}


if __name__ == "__main__":
    for name, table in run().items():
        print(f"\n== {name} ==\n{table.to_string(index=False)}")

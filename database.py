from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "food_wastage.db"

TABLE_CONFIG = {
    "providers": {
        "csv": "providers_data.csv",
        "columns": ["Provider_ID", "Name", "Type", "Address", "City", "Contact"],
    },
    "receivers": {
        "csv": "receivers_data.csv",
        "columns": ["Receiver_ID", "Name", "Type", "City", "Contact"],
    },
    "food_listings": {
        "csv": "food_listings_data.csv",
        "columns": [
            "Food_ID", "Food_Name", "Quantity", "Expiry_Date", "Provider_ID",
            "Provider_Type", "Location", "Food_Type", "Meal_Type",
        ],
    },
    "claims": {
        "csv": "claims_data.csv",
        "columns": ["Claim_ID", "Food_ID", "Receiver_ID", "Status", "Timestamp"],
    },
}

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS providers (
    Provider_ID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Type TEXT NOT NULL,
    Address TEXT NOT NULL,
    City TEXT NOT NULL,
    Contact TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS receivers (
    Receiver_ID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Type TEXT NOT NULL,
    City TEXT NOT NULL,
    Contact TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS food_listings (
    Food_ID INTEGER PRIMARY KEY,
    Food_Name TEXT NOT NULL,
    Quantity INTEGER NOT NULL CHECK (Quantity >= 0),
    Expiry_Date TEXT NOT NULL,
    Provider_ID INTEGER NOT NULL,
    Provider_Type TEXT NOT NULL,
    Location TEXT NOT NULL,
    Food_Type TEXT NOT NULL,
    Meal_Type TEXT NOT NULL,
    FOREIGN KEY (Provider_ID) REFERENCES providers(Provider_ID) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS claims (
    Claim_ID INTEGER PRIMARY KEY,
    Food_ID INTEGER NOT NULL,
    Receiver_ID INTEGER NOT NULL,
    Status TEXT NOT NULL CHECK (Status IN ('Pending', 'Completed', 'Cancelled')),
    Timestamp TEXT NOT NULL,
    FOREIGN KEY (Food_ID) REFERENCES food_listings(Food_ID) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (Receiver_ID) REFERENCES receivers(Receiver_ID) ON UPDATE CASCADE ON DELETE CASCADE
);
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database(force: bool = False) -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA_SQL)
        if force or _tables_are_empty(conn):
            load_csv_data(conn)


def _tables_are_empty(conn: sqlite3.Connection) -> bool:
    for table in TABLE_CONFIG:
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        if count > 0:
            return False
    return True


def load_csv_data(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM claims")
    conn.execute("DELETE FROM food_listings")
    conn.execute("DELETE FROM receivers")
    conn.execute("DELETE FROM providers")

    for table, config in TABLE_CONFIG.items():
        path = DATA_DIR / config["csv"]
        df = pd.read_csv(path)
        df = df[config["columns"]].drop_duplicates()
        if table == "food_listings":
            df["Expiry_Date"] = pd.to_datetime(df["Expiry_Date"], errors="coerce").dt.strftime("%Y-%m-%d")
        if table == "claims":
            df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
        df.to_sql(table, conn, if_exists="append", index=False)


def read_table(table: str) -> pd.DataFrame:
    if table not in TABLE_CONFIG:
        raise ValueError(f"Unknown table: {table}")
    with get_connection() as conn:
        return pd.read_sql_query(f"SELECT * FROM {table}", conn)


def run_query(sql: str, params: tuple[Any, ...] | dict[str, Any] | None = None) -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(sql, conn, params=params or ())


def execute(sql: str, params: tuple[Any, ...] = ()) -> None:
    with get_connection() as conn:
        conn.execute(sql, params)
        conn.commit()


def next_id(table: str, id_column: str) -> int:
    with get_connection() as conn:
        value = conn.execute(f"SELECT COALESCE(MAX({id_column}), 0) + 1 FROM {table}").fetchone()[0]
        return int(value)

"""Simple SQL Server connection helper for PocketVault."""

import os
from pathlib import Path
import pyodbc
from dotenv import load_dotenv

load_dotenv()


def build_conn_str(database: str | None = None) -> str:
    """Build an ODBC Driver 18 connection string from .env variables."""
    db_name = database or os.getenv("DB_NAME", "SmartWalletFinanceDB").strip()
    server = os.getenv("DB_SERVER", "localhost").strip()
    port = os.getenv("DB_PORT", "").strip()
    if port and "\\" not in server and "," not in server:
        server = f"{server},{port}"

    parts = [
        f"DRIVER={os.getenv('DB_DRIVER', '{ODBC Driver 18 for SQL Server}')}",
        f"SERVER={server}",
        f"DATABASE={db_name}",
        f"Encrypt={os.getenv('DB_ENCRYPT', 'yes').strip()}",
        f"TrustServerCertificate={os.getenv('DB_TRUST_SERVER_CERTIFICATE', 'yes').strip()}",
    ]
    if os.getenv("DB_TRUSTED_CONNECTION", "yes").strip().lower() in ("yes", "true", "1"):
        parts.append("Trusted_Connection=yes")
    else:
        parts.append(f"UID={os.getenv('DB_USERNAME', '')}")
        parts.append(f"PWD={os.getenv('DB_PASSWORD', '')}")
    return ";".join(parts) + ";"


def get_connection() -> pyodbc.Connection:
    return pyodbc.connect(build_conn_str(), autocommit=False)


def init_db() -> None:
    """Create SmartWalletFinanceDB (if missing) and apply app/schema.sql."""
    db_name = os.getenv("DB_NAME", "SmartWalletFinanceDB").strip()
    with pyodbc.connect(build_conn_str("master"), autocommit=True) as master:
        cur = master.cursor()
        cur.execute("SELECT DB_ID(?)", (db_name,))
        if cur.fetchone()[0] is None:
            cur.execute(f"CREATE DATABASE [{db_name}]")

    schema_path = Path(__file__).resolve().parent / "schema.sql"
    sql_text = schema_path.read_text(encoding="utf-8")
    batches = [b.strip() for b in sql_text.split("\nGO") if b.strip()]

    with get_connection() as conn:
        cur = conn.cursor()
        for batch in batches:
            cur.execute(batch)
        conn.commit()

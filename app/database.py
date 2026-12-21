"""Database connection lifecycle and SQL Server schema initialization."""

from pathlib import Path
import re
import click
import pyodbc
from flask import current_app, g

_SAFE_DB_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")


def get_conn() -> pyodbc.Connection:
    """Return a request-scoped pyodbc connection."""
    if "_pv_db_conn" not in g:
        g._pv_db_conn = pyodbc.connect(current_app.config["DB_CONNECTION_STRING"], autocommit=False)
    return g._pv_db_conn


def close_conn(_err=None) -> None:
    """Close request-scoped connection on app context teardown."""
    conn = g.pop("_pv_db_conn", None)
    if conn is not None:
        conn.close()


def _split_batches(sql_text: str) -> list[str]:
    batches: list[str] = []
    lines: list[str] = []
    for line in sql_text.splitlines():
        if line.strip().upper() == "GO":
            stmt = "\n".join(lines).strip()
            if stmt:
                batches.append(stmt)
            lines = []
        else:
            lines.append(line)
    tail = "\n".join(lines).strip()
    if tail:
        batches.append(tail)
    return batches


def initialize_database(
    master_conn_str: str,
    target_conn_str: str,
    db_name: str,
    schema_path: Path,
) -> None:
    if not _SAFE_DB_RE.match(db_name):
        raise ValueError(f"Unsafe database name: {db_name!r}")

    with pyodbc.connect(master_conn_str, autocommit=True) as master:
        cur = master.cursor()
        cur.execute("SELECT DB_ID(?)", (db_name,))
        row = cur.fetchone()
        if row is None or row[0] is None:
            cur.execute(f"CREATE DATABASE [{db_name}]")

    batches = _split_batches(schema_path.read_text(encoding="utf-8"))
    with pyodbc.connect(target_conn_str, autocommit=False) as conn:
        cur = conn.cursor()
        for batch in batches:
            cur.execute(batch)
        conn.commit()


@click.command("init-db")
def init_db_command() -> None:
    """Create SmartWalletFinanceDB if needed and apply schema.sql."""
    cfg = current_app.config
    schema_path = Path(current_app.root_path) / "schema.sql"
    initialize_database(
        master_conn_str=cfg["MASTER_CONNECTION_STRING"],
        target_conn_str=cfg["DB_CONNECTION_STRING"],
        db_name=cfg["DB_NAME"],
        schema_path=schema_path,
    )
    click.echo(f"Initialized SQL Server database '{cfg['DB_NAME']}' successfully.")


def init_app(app) -> None:
    app.teardown_appcontext(close_conn)
    app.cli.add_command(init_db_command)

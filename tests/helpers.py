import sqlite3
from contextlib import closing
from pathlib import Path


def run_sql(database: Path, sql: str) -> list[tuple]:
    """Run a SELECT on the test database and return all the rows."""
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute(sql).fetchall()

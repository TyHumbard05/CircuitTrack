import re
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.db import Base  # noqa: E402
from app import models  # noqa: E402,F401


def test_postgresql_script_covers_every_orm_table_and_column():
    sql = (BACKEND_DIR / "database.sql").read_text(encoding="utf-8")

    for table in Base.metadata.sorted_tables:
        match = re.search(
            rf"CREATE\s+TABLE\s+{re.escape(table.name)}\s*\((.*?)\);",
            sql,
            re.IGNORECASE | re.DOTALL,
        )
        assert match, f"database.sql is missing table {table.name}"
        table_sql = match.group(1)
        for column in table.columns:
            assert re.search(
                rf"(?m)^\s*{re.escape(column.name)}\s+",
                table_sql,
                re.IGNORECASE,
            ), f"database.sql is missing {table.name}.{column.name}"


def test_postgresql_script_is_complete_and_self_contained():
    sql = (BACKEND_DIR / "database.sql").read_text(encoding="utf-8")
    assert "\\set ON_ERROR_STOP on" in sql
    assert "CREATE ROLE circuittrack_app" in sql
    assert "CircuitTrack_ChangeMe_2026!" in sql
    assert "INSERT INTO customer" in sql
    assert "INSERT INTO repair_job" in sql
    assert "BEGIN;" in sql and "COMMIT;" in sql
    assert "GRANT SELECT, INSERT, UPDATE, DELETE" in sql

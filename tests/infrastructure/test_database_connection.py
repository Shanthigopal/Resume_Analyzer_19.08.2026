"""SQLite connection safety tests."""

from pathlib import Path

from resume_analyzer.infrastructure.db.connection import connect


def test_connect_creates_parent_directory_and_enables_safety_pragmas(tmp_path: Path) -> None:
    database_path = tmp_path / "nested" / "data.sqlite3"

    with connect(database_path) as connection:
        assert database_path.exists()
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert connection.execute("PRAGMA busy_timeout").fetchone()[0] == 5000
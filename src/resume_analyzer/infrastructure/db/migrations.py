"""Small, deterministic migration runner for the SQLite adapter."""

from pathlib import Path

from resume_analyzer.infrastructure.db.connection import connect


def apply_migrations(database_path: Path, migrations_directory: Path) -> None:
    """Apply ordered SQL migrations exactly once to a database."""
    migration_files = sorted(migrations_directory.glob("*.sql"))
    with connect(database_path) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations "
            "(filename TEXT PRIMARY KEY NOT NULL)"
        )
        applied = {
            row[0]
            for row in connection.execute("SELECT filename FROM schema_migrations")
        }
        for migration_file in migration_files:
            if migration_file.name in applied:
                continue
            connection.executescript(migration_file.read_text(encoding="utf-8"))
            connection.execute(
                "INSERT INTO schema_migrations(filename) VALUES (?)",
                (migration_file.name,),
            )
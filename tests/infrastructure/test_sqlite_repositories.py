"""SQLite adapter integration tests."""

from pathlib import Path

from resume_analyzer.infrastructure.db.migrations import apply_migrations
from resume_analyzer.infrastructure.db.unit_of_work import UnitOfWork


def test_migrations_are_applied_once(tmp_path: Path) -> None:
	database_path = tmp_path / "app.sqlite3"
	migrations = Path(__file__).parents[2] / "migrations"

	apply_migrations(database_path, migrations)
	apply_migrations(database_path, migrations)

	with UnitOfWork(database_path) as unit_of_work:
		tables = {
			row[0]
			for row in unit_of_work.connection.execute(
				"SELECT name FROM sqlite_master WHERE type = 'table'"
			)
		}
	assert {"resumes", "analysis_jobs", "consent_records", "audit_events"} <= tables

"""SQLite unit-of-work transaction boundary."""

from types import TracebackType
from typing import Self

from resume_analyzer.infrastructure.db.connection import connect


class UnitOfWork:
	"""Manage one SQLite transaction for an application operation."""

	def __init__(self, database_path):
		self._database_path = database_path
		self.connection = None

	def __enter__(self) -> Self:
		self.connection = connect(self._database_path)
		return self

	def __exit__(
		self,
		exception_type: type[BaseException] | None,
		exception: BaseException | None,
		traceback: TracebackType | None,
	) -> None:
		if self.connection is None:
			return
		try:
			if exception_type is None:
				self.connection.commit()
			else:
				self.connection.rollback()
		finally:
			self.connection.close()

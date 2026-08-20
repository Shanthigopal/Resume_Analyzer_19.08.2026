"""Analysis job state transitions and retry coordination."""


class JobRunner:
    """Run queued analysis jobs without owning domain decisions."""

    def run_once(self) -> None:
        """Process one eligible job; implementation belongs in the adapter layer."""
        raise NotImplementedError

"""History storage for analysis records."""


class HistoryStore:
    """In-memory history store."""

    def __init__(self) -> None:
        self.records: list[dict] = []

    def add(self, record: dict) -> None:
        """Add a history record."""
        self.records.append(record)

    def list_records(self) -> list[dict]:
        """List all history records."""
        return self.records


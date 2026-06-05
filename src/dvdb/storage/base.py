from __future__ import annotations

from typing import Protocol

from dvdb.models import VectorRecord


class VectorStorage(Protocol):
    @property
    def engine_name(self) -> str: ...

    def upsert_many(self, records: list[VectorRecord]) -> int: ...

    def get(self, record_id: str) -> VectorRecord | None: ...

    def all_records(self) -> list[VectorRecord]: ...

    def count(self) -> int: ...

    def close(self) -> None: ...

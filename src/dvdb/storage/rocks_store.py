from __future__ import annotations

import json
from pathlib import Path

from dvdb.models import VectorRecord


class RocksVectorStorage:
    def __init__(self, path: Path):
        try:
            from rocksdict import Rdict
        except ImportError as exc:  # pragma: no cover - optional dependency
            message = "Install requirements-optional.txt to enable RocksDB-compatible storage."
            raise RuntimeError(message) from exc
        path.mkdir(parents=True, exist_ok=True)
        self.db = Rdict(str(path))

    @property
    def engine_name(self) -> str:
        return "rocksdb"

    def upsert_many(self, records: list[VectorRecord]) -> int:
        for record in records:
            self.db[record.id] = json.dumps(
                {
                    "id": record.id,
                    "vector": record.vector,
                    "text": record.text,
                    "metadata": record.metadata,
                    "links": record.links,
                }
            )
        return len(records)

    def get(self, record_id: str) -> VectorRecord | None:
        raw = self.db.get(record_id)
        return _decode(raw) if raw else None

    def all_records(self) -> list[VectorRecord]:
        return [_decode(value) for _, value in self.db.items()]

    def count(self) -> int:
        return len(self.db)

    def close(self) -> None:
        self.db.close()


def _decode(raw: str) -> VectorRecord:
    payload = json.loads(raw)
    return VectorRecord(**payload)

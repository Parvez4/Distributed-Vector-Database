from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from threading import RLock

from dvdb.models import VectorRecord


class SQLiteVectorStorage:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.lock = RLock()
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS vectors (
              id TEXT PRIMARY KEY,
              vector TEXT NOT NULL,
              text TEXT NOT NULL,
              metadata TEXT NOT NULL,
              links TEXT NOT NULL
            )
            """
        )
        self.connection.commit()

    @property
    def engine_name(self) -> str:
        return "sqlite"

    def upsert_many(self, records: list[VectorRecord]) -> int:
        rows = [
            (
                record.id,
                json.dumps(record.vector),
                record.text,
                json.dumps(record.metadata),
                json.dumps(record.links),
            )
            for record in records
        ]
        with self.lock:
            self.connection.executemany(
                """
                INSERT INTO vectors(id, vector, text, metadata, links)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                  vector = excluded.vector,
                  text = excluded.text,
                  metadata = excluded.metadata,
                  links = excluded.links
                """,
                rows,
            )
            self.connection.commit()
        return len(rows)

    def get(self, record_id: str) -> VectorRecord | None:
        with self.lock:
            row = self.connection.execute(
                "SELECT id, vector, text, metadata, links FROM vectors WHERE id = ?",
                (record_id,),
            ).fetchone()
        return _row_to_record(row) if row else None

    def all_records(self) -> list[VectorRecord]:
        with self.lock:
            rows = self.connection.execute("SELECT id, vector, text, metadata, links FROM vectors").fetchall()
        return [_row_to_record(row) for row in rows]

    def count(self) -> int:
        with self.lock:
            return int(self.connection.execute("SELECT COUNT(*) FROM vectors").fetchone()[0])

    def close(self) -> None:
        with self.lock:
            self.connection.close()


def _row_to_record(row: tuple[str, str, str, str, str]) -> VectorRecord:
    return VectorRecord(
        id=row[0],
        vector=json.loads(row[1]),
        text=row[2],
        metadata=json.loads(row[3]),
        links=json.loads(row[4]),
    )

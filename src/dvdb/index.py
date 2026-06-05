from __future__ import annotations

import heapq
import math

from dvdb.models import SearchHit, VectorRecord


class VectorIndex:
    def __init__(self, records: list[VectorRecord] | None = None):
        self.records = records or []

    def refresh(self, records: list[VectorRecord]) -> None:
        self.records = records

    def search(self, query_vector: list[float], top_k: int) -> list[SearchHit]:
        scored = [
            SearchHit(
                id=record.id,
                text=record.text,
                score=cosine_similarity(query_vector, record.vector),
                metadata=record.metadata,
                path=[record.id],
            )
            for record in self.records
        ]
        return heapq.nlargest(max(top_k, 1), scored, key=lambda hit: hit.score)


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("vector dimensions do not match")
    dot = sum(a * b for a, b in zip(left, right, strict=True))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if not left_norm or not right_norm:
        return 0.0
    return dot / (left_norm * right_norm)

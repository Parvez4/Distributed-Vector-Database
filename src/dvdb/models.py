from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class VectorRecord:
    id: str
    vector: list[float]
    text: str
    metadata: dict[str, str] = field(default_factory=dict)
    links: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class SearchHit:
    id: str
    text: str
    score: float
    metadata: dict[str, str]
    path: list[str] = field(default_factory=list)

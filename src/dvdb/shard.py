from __future__ import annotations

import hashlib


class RendezvousHash:
    def __init__(self, nodes: list[str]):
        if not nodes:
            raise ValueError("at least one node is required")
        self.nodes = nodes

    def owner(self, key: str) -> str:
        return max(self.nodes, key=lambda node: self._score(node, key))

    @staticmethod
    def _score(node: str, key: str) -> int:
        digest = hashlib.sha256(f"{node}:{key}".encode()).digest()
        return int.from_bytes(digest, "big")

from __future__ import annotations

import networkx as nx

from dvdb.models import SearchHit, VectorRecord


class GraphRAGExpander:
    def __init__(self, records: list[VectorRecord]):
        self.records = {record.id: record for record in records}
        self.graph = nx.DiGraph()
        for record in records:
            self.graph.add_node(record.id)
            for link in record.links:
                self.graph.add_edge(record.id, link)
                self.graph.add_edge(link, record.id)

    def expand(self, hits: list[SearchHit], max_neighbors: int = 2) -> list[SearchHit]:
        expanded: dict[str, SearchHit] = {hit.id: hit for hit in hits}
        for hit in hits:
            if hit.id not in self.graph:
                continue
            for neighbor in list(self.graph.neighbors(hit.id))[:max_neighbors]:
                record = self.records.get(neighbor)
                if not record or neighbor in expanded:
                    continue
                expanded[neighbor] = SearchHit(
                    id=record.id,
                    text=record.text,
                    score=hit.score * 0.82,
                    metadata={**record.metadata, "graph_expanded": "true"},
                    path=[*hit.path, neighbor],
                )
        return sorted(expanded.values(), key=lambda item: item.score, reverse=True)

from __future__ import annotations

import grpc

from dvdb.embedding import embed_text
from dvdb.models import SearchHit, VectorRecord
from dvdb.proto import vector_store_pb2, vector_store_pb2_grpc
from dvdb.shard import RendezvousHash


class DistributedVectorClient:
    def __init__(self, targets: list[str]):
        self.targets = targets
        self.hash = RendezvousHash(targets)
        self.stubs = {
            target: vector_store_pb2_grpc.VectorStoreStub(grpc.insecure_channel(target)) for target in targets
        }

    def upsert(self, records: list[VectorRecord]) -> int:
        by_target: dict[str, list[VectorRecord]] = {target: [] for target in self.targets}
        for record in records:
            by_target[self.hash.owner(record.id)].append(record)
        inserted = 0
        for target, batch in by_target.items():
            if not batch:
                continue
            response = self.stubs[target].Upsert(
                vector_store_pb2.UpsertRequest(records=[_record_to_proto(record) for record in batch])
            )
            inserted += response.inserted
        return inserted

    def search(self, query_text: str, top_k: int = 5, graph_rag: bool = False) -> list[SearchHit]:
        query_vector = embed_text(query_text)
        hits: list[SearchHit] = []
        for stub in self.stubs.values():
            response = stub.Search(
                vector_store_pb2.SearchRequest(
                    query_text=query_text,
                    query_vector=query_vector,
                    top_k=top_k,
                    graph_rag=graph_rag,
                )
            )
            hits.extend(_hit_from_proto(hit) for hit in response.hits)
        return sorted(hits, key=lambda hit: hit.score, reverse=True)[:top_k]

    def health(self) -> list[dict[str, str | int]]:
        statuses = []
        for target, stub in self.stubs.items():
            response = stub.Health(vector_store_pb2.HealthRequest())
            statuses.append(
                {
                    "target": target,
                    "node_id": response.node_id,
                    "records": response.records,
                    "storage_engine": response.storage_engine,
                }
            )
        return statuses


def _record_to_proto(record: VectorRecord):
    return vector_store_pb2.VectorRecord(
        id=record.id,
        vector=record.vector,
        text=record.text,
        metadata=record.metadata,
        links=record.links,
    )


def _hit_from_proto(hit) -> SearchHit:
    return SearchHit(
        id=hit.id,
        text=hit.text,
        score=hit.score,
        metadata=dict(hit.metadata),
        path=list(hit.path),
    )

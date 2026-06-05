from __future__ import annotations

import time

import grpc

from dvdb.embedding import embed_text
from dvdb.graph import GraphRAGExpander
from dvdb.index import VectorIndex
from dvdb.models import SearchHit, VectorRecord
from dvdb.proto import vector_store_pb2, vector_store_pb2_grpc
from dvdb.s3_snapshots import SnapshotManager
from dvdb.storage.base import VectorStorage


class VectorStoreService(vector_store_pb2_grpc.VectorStoreServicer):
    def __init__(self, node_id: str, storage: VectorStorage, data_dir):
        self.node_id = node_id
        self.storage = storage
        self.index = VectorIndex(storage.all_records())
        self.snapshots = SnapshotManager(data_dir)

    def Upsert(self, request, context):
        records = [_record_from_proto(record) for record in request.records]
        inserted = self.storage.upsert_many(records)
        self.index.refresh(self.storage.all_records())
        return vector_store_pb2.UpsertResponse(inserted=inserted)

    def Search(self, request, context):
        started = time.perf_counter()
        query_vector = list(request.query_vector) or embed_text(request.query_text)
        top_k = request.top_k or 5
        hits = self.index.search(query_vector, top_k)
        if request.graph_rag:
            hits = GraphRAGExpander(self.storage.all_records()).expand(hits)[:top_k]
        latency_ms = (time.perf_counter() - started) * 1000
        return vector_store_pb2.SearchResponse(
            hits=[_hit_to_proto(hit) for hit in hits],
            latency_ms=latency_ms,
            served_by=self.node_id,
        )

    def Get(self, request, context):
        record = self.storage.get(request.id)
        return vector_store_pb2.GetResponse(
            found=record is not None,
            record=_record_to_proto(record) if record else None,
        )

    def Health(self, request, context):
        return vector_store_pb2.HealthResponse(
            node_id=self.node_id,
            records=self.storage.count(),
            storage_engine=self.storage.engine_name,
        )

    def Snapshot(self, request, context):
        destination = request.destination or "snapshots"
        uri, size = self.snapshots.create_local_snapshot(destination)
        return vector_store_pb2.SnapshotResponse(uri=uri, bytes_written=size)


def abort_unavailable(context, detail: str):
    context.abort(grpc.StatusCode.UNAVAILABLE, detail)


def _record_from_proto(record) -> VectorRecord:
    return VectorRecord(
        id=record.id,
        vector=list(record.vector),
        text=record.text,
        metadata=dict(record.metadata),
        links=list(record.links),
    )


def _record_to_proto(record: VectorRecord):
    return vector_store_pb2.VectorRecord(
        id=record.id,
        vector=record.vector,
        text=record.text,
        metadata=record.metadata,
        links=record.links,
    )


def _hit_to_proto(hit: SearchHit):
    return vector_store_pb2.SearchHit(
        id=hit.id,
        text=hit.text,
        score=hit.score,
        metadata=hit.metadata,
        path=hit.path,
    )

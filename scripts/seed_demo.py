from __future__ import annotations

import argparse

from dvdb.client import DistributedVectorClient
from dvdb.embedding import embed_text
from dvdb.models import VectorRecord

DOCS = [
    (
        "rag-overview",
        "Retrieval augmented generation combines search with language model context.",
        ["llamaindex"],
    ),
    (
        "graph-rag",
        "GraphRAG expands retrieval through document relationships and entity neighborhoods.",
        ["rag-overview"],
    ),
    (
        "llamaindex",
        "LlamaIndex provides abstractions for indexes, retrievers, and document ingestion.",
        ["rag-overview"],
    ),
    ("s3-snapshots", "S3 snapshots help persist index and storage state for recovery.", ["graph-rag"]),
    (
        "rocksdb-storage",
        "RocksDB is an embedded key-value store used for high-throughput local persistence.",
        ["s3-snapshots"],
    ),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", action="append")
    args = parser.parse_args()
    client = DistributedVectorClient(args.target or ["127.0.0.1:50051"])
    records = [
        VectorRecord(id=doc_id, vector=embed_text(text), text=text, metadata={"source": "demo"}, links=links)
        for doc_id, text, links in DOCS
    ]
    print(client.upsert(records))
    for hit in client.search(
        query_text="How does GraphRAG use neighboring documents?",
        top_k=3,
        graph_rag=True,
    ):
        print(f"{hit.id} score={hit.score:.3f} path={' > '.join(hit.path)}")


if __name__ == "__main__":
    main()

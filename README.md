# Distributed Vector Database for AI Applications

A production-style portfolio project that demonstrates a distributed vector database for RAG and AI retrieval workloads. It uses Python, gRPC node communication, a RocksDB-compatible storage option, GraphRAG expansion, LlamaIndex adapters, and S3 snapshot hooks.

## What It Shows

- gRPC service for vector upsert, search, get, health, and snapshot operations.
- Rendezvous hashing client that shards records across vector nodes.
- Persistent vector storage with SQLite by default and optional RocksDB-compatible storage through `rocksdict`.
- Deterministic local embeddings for demos and tests, with a clean replacement point for real embedding APIs.
- GraphRAG-style expansion that follows document links to add context-aware neighboring chunks.
- Optional LlamaIndex node conversion for integration with retrievers and query engines.
- Local snapshot archives with an S3 upload helper.

## Architecture

```mermaid
flowchart LR
  Client["DistributedVectorClient"] --> Hash["Rendezvous Hash"]
  Hash --> NodeA["gRPC Node A"]
  Hash --> NodeB["gRPC Node B"]
  NodeA --> StoreA["SQLite / RocksDB"]
  NodeB --> StoreB["SQLite / RocksDB"]
  NodeA --> IndexA["VectorIndex"]
  NodeB --> IndexB["VectorIndex"]
  IndexA --> Graph["GraphRAGExpander"]
  IndexB --> Graph
  NodeA --> Snapshots["Local + S3 Snapshots"]
```

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/generate_proto.py
python -m dvdb.server --node-id node-a --port 50051
```

In another terminal:

```bash
.venv\Scripts\activate
$env:PYTHONPATH="src"
python scripts/seed_demo.py --target 127.0.0.1:50051
```

Two-node Docker demo:

```bash
docker compose up --build
```

In another terminal:

```bash
python scripts/seed_demo.py --target 127.0.0.1:50051 --target 127.0.0.1:50052
```

Run tests:

```bash
$env:PYTHONPATH="src"
pytest -q
ruff check src tests
```

## Optional RocksDB and LlamaIndex

```bash
pip install -r requirements-optional.txt
python -m dvdb.server --storage-engine rocksdb --data-dir data/node-a
```

The `dvdb.llama_adapter.hits_to_llama_nodes` helper converts search results into LlamaIndex `NodeWithScore` objects when `llama-index-core` is installed.

## API Surface

- `Upsert(records)` stores vectors, text, metadata, and graph links.
- `Search(query_vector, query_text, top_k, graph_rag)` returns similarity-ranked hits.
- `Get(id)` fetches a single record.
- `Health()` reports node id, record count, and storage engine.
- `Snapshot(destination)` creates a compressed local snapshot that can be uploaded to S3.

## Resume Bullets

- Built a distributed vector database prototype with Python gRPC nodes, rendezvous hashing, persistent storage, and context-aware GraphRAG expansion for AI retrieval workloads.
- Implemented vector upsert/search APIs, SQLite and optional RocksDB-compatible storage, S3 snapshot hooks, and LlamaIndex result adapters.
- Added tests for deterministic embeddings, sharding, storage round trips, vector ranking, and graph-based retrieval expansion.

from __future__ import annotations

import argparse
from concurrent import futures

import grpc

from dvdb.config import Settings
from dvdb.factory import create_storage
from dvdb.proto import vector_store_pb2_grpc
from dvdb.service import VectorStoreService


def serve(settings: Settings) -> grpc.Server:
    storage = create_storage(settings.storage_engine, settings.data_dir)
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=16))
    vector_store_pb2_grpc.add_VectorStoreServicer_to_server(
        VectorStoreService(settings.node_id, storage, settings.data_dir),
        server,
    )
    server.add_insecure_port(f"{settings.host}:{settings.port}")
    server.start()
    return server


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--node-id", default="node-a")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=50051)
    parser.add_argument("--data-dir", default="data/node-a")
    parser.add_argument("--storage-engine", choices=["sqlite", "rocksdb"], default="sqlite")
    args = parser.parse_args()
    settings = Settings(
        node_id=args.node_id,
        host=args.host,
        port=args.port,
        data_dir=args.data_dir,
        storage_engine=args.storage_engine,
    )
    server = serve(settings)
    print(f"{settings.node_id} listening on {settings.host}:{settings.port} using {settings.storage_engine}")
    server.wait_for_termination()


if __name__ == "__main__":
    main()

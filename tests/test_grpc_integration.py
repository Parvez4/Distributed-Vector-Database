import socket

from dvdb.client import DistributedVectorClient
from dvdb.config import Settings
from dvdb.embedding import embed_text
from dvdb.models import VectorRecord
from dvdb.server import serve


def test_grpc_server_client_round_trip(tmp_path):
    port = _free_port()
    server = serve(
        Settings(
            node_id="test-node",
            port=port,
            data_dir=tmp_path / "node",
            storage_engine="sqlite",
        )
    )
    try:
        client = DistributedVectorClient([f"127.0.0.1:{port}"])
        inserted = client.upsert(
            [
                VectorRecord(
                    id="doc-grpc",
                    vector=embed_text("gRPC distributed vector search"),
                    text="gRPC distributed vector search",
                    metadata={"kind": "test"},
                    links=[],
                )
            ]
        )
        hits = client.search("distributed vector search", top_k=1)
        health = client.health()
        assert inserted == 1
        assert hits[0].id == "doc-grpc"
        assert health[0]["records"] == 1
    finally:
        server.stop(grace=0)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])

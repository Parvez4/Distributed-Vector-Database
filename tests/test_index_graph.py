from dvdb.embedding import embed_text
from dvdb.graph import GraphRAGExpander
from dvdb.index import VectorIndex
from dvdb.models import VectorRecord


def test_vector_index_returns_relevant_hit():
    records = [
        VectorRecord("a", embed_text("RocksDB persistence"), "RocksDB persistence"),
        VectorRecord("b", embed_text("frontend forms"), "frontend forms"),
    ]
    hits = VectorIndex(records).search(embed_text("RocksDB storage"), top_k=1)
    assert hits[0].id == "a"


def test_graph_expander_adds_neighbor_path():
    records = [
        VectorRecord("seed", embed_text("GraphRAG"), "GraphRAG", links=["neighbor"]),
        VectorRecord("neighbor", embed_text("LlamaIndex"), "LlamaIndex", links=[]),
    ]
    hits = VectorIndex(records).search(embed_text("GraphRAG"), top_k=1)
    expanded = GraphRAGExpander(records).expand(hits)
    assert any(hit.id == "neighbor" and hit.path == ["seed", "neighbor"] for hit in expanded)

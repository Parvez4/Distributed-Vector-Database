from dvdb.embedding import embed_text


def test_embedding_is_deterministic_and_normalized():
    first = embed_text("GraphRAG vector search")
    second = embed_text("GraphRAG vector search")
    assert first == second
    assert round(sum(value * value for value in first), 5) == 1.0

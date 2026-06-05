from __future__ import annotations

from dvdb.models import SearchHit


def hits_to_llama_nodes(hits: list[SearchHit]):
    try:
        from llama_index.core.schema import NodeWithScore, TextNode
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError("Install requirements-optional.txt to enable LlamaIndex node conversion.") from exc
    return [
        NodeWithScore(
            node=TextNode(id_=hit.id, text=hit.text, metadata=hit.metadata),
            score=hit.score,
        )
        for hit in hits
    ]

from dvdb.embedding import embed_text
from dvdb.models import VectorRecord
from dvdb.storage.sqlite_store import SQLiteVectorStorage


def test_sqlite_storage_round_trip(tmp_path):
    storage = SQLiteVectorStorage(tmp_path / "vectors.sqlite")
    record = VectorRecord("doc-1", embed_text("distributed vector database"), "distributed vector database")
    assert storage.upsert_many([record]) == 1
    assert storage.count() == 1
    assert storage.get("doc-1") == record
    storage.close()

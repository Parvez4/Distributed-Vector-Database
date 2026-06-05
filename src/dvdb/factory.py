from pathlib import Path

from dvdb.storage.base import VectorStorage
from dvdb.storage.rocks_store import RocksVectorStorage
from dvdb.storage.sqlite_store import SQLiteVectorStorage


def create_storage(engine: str, data_dir: Path) -> VectorStorage:
    if engine == "rocksdb":
        return RocksVectorStorage(data_dir / "rocksdb")
    if engine == "sqlite":
        return SQLiteVectorStorage(data_dir / "vectors.sqlite")
    raise ValueError(f"unsupported storage engine: {engine}")

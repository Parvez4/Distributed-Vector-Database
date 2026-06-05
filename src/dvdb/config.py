from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    node_id: str = "node-a"
    host: str = "127.0.0.1"
    port: int = 50051
    data_dir: Path = Path("data/node-a")
    vector_dimensions: int = 128
    storage_engine: str = "sqlite"
    s3_bucket: str | None = None
    s3_prefix: str = "dvdb"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", env_prefix="DVDB_")

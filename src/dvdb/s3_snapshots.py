from __future__ import annotations

import tarfile
import time
from pathlib import Path


class SnapshotManager:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir

    def create_local_snapshot(self, destination: str) -> tuple[str, int]:
        target = Path(destination)
        if target.suffix != ".gz":
            target = target / f"dvdb-snapshot-{int(time.time())}.tar.gz"
        target.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(target, "w:gz") as archive:
            if self.data_dir.exists():
                archive.add(self.data_dir, arcname=self.data_dir.name)
        return str(target), target.stat().st_size

    def upload_to_s3(self, local_path: str, bucket: str, key: str) -> str:
        import boto3

        boto3.client("s3").upload_file(local_path, bucket, key)
        return f"s3://{bucket}/{key}"

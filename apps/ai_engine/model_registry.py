import hashlib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ModelRecord:
    name: str
    path: Path
    provenance: str
    verified: bool = False

    def sha256(self) -> str:
        digest = hashlib.sha256()
        with self.path.open("rb") as model_file:
            for chunk in iter(lambda: model_file.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    @property
    def version(self) -> str:
        return f"{self.name}:{self.sha256()[:12]}"


class ModelRegistry:
    def __init__(self, records: list[ModelRecord] | None = None):
        self.records = {record.name: record for record in records or []}

    def register(self, record: ModelRecord) -> None:
        self.records[record.name] = record

    def get(self, name: str) -> ModelRecord:
        return self.records[name]

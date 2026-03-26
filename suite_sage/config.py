from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    root_dir: Path
    data_dir: Path
    db_path: Path
    host: str = "127.0.0.1"
    port: int = 8765

    @property
    def static_dir(self) -> Path:
        return self.root_dir / "suite_sage" / "web" / "static"


def get_settings(host: str = "127.0.0.1", port: int = 8765) -> Settings:
    root_dir = Path(__file__).resolve().parents[1]
    data_dir = root_dir / "data"
    db_path = data_dir / "suite_sage.db"
    return Settings(root_dir=root_dir, data_dir=data_dir, db_path=db_path, host=host, port=port)

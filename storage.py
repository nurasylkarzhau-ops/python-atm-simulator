"""Local JSON persistence."""
import json
from dataclasses import asdict
from pathlib import Path
from models import Client


class Storage:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> dict[int, Client]:
        if not self.path.exists():
            return {}
        rows = json.loads(self.path.read_text(encoding='utf-8'))
        return {row['client_id']: Client(**row) for row in rows}

    def save(self, clients: dict[int, Client]) -> None:
        temp = self.path.with_suffix('.tmp')
        temp.write_text(json.dumps([asdict(c) for c in clients.values()],
                                   indent=2, ensure_ascii=False), encoding='utf-8')
        temp.replace(self.path)

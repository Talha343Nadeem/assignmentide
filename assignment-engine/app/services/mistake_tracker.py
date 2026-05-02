import json
from pathlib import Path


class MistakeTracker:
    def __init__(self, storage_path: str = "data/mistakes.json") -> None:
        self.storage_file = Path(storage_path)
        self.storage_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.storage_file.exists():
            self.storage_file.write_text("{}", encoding="utf-8")

    def _read(self) -> dict:
        return json.loads(self.storage_file.read_text(encoding="utf-8"))

    def _write(self, payload: dict) -> None:
        self.storage_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def record(self, user_id: str, question_id: str, category: str) -> None:
        data = self._read()
        user_bucket = data.setdefault(user_id, {})
        q_bucket = user_bucket.setdefault(question_id, {"attempts": 0, "categories": {}})
        q_bucket["attempts"] += 1
        q_bucket["categories"][category] = q_bucket["categories"].get(category, 0) + 1
        self._write(data)

    def dominant_category(self, user_id: str, question_id: str) -> str | None:
        data = self._read()
        categories = (
            data.get(user_id, {}).get(question_id, {}).get("categories", {})
        )
        if not categories:
            return None
        return max(categories, key=categories.get)

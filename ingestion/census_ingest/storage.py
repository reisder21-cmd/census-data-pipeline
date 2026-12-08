"""Where pipeline output goes. Local disk now; S3 in Phase 3 (same interface)."""

import json
from pathlib import Path

DATASET = "census_acs5"


def raw_key(vintage: int) -> str:
    """Path for the untouched API response."""
    return f"bronze/{DATASET}/raw/vintage={vintage}/response.json"


def records_key(vintage: int) -> str:
    """Path for the clean records."""
    return f"bronze/{DATASET}/records/vintage={vintage}/records.jsonl"


def to_json_lines(records: list[dict]) -> str:
    """One JSON object per line, ending with a newline."""
    lines = []
    for r in records:
        lines.append(json.dumps(r))
    return "\n".join(lines) + "\n"


class LocalStorage:
    """Writes files under a root folder, the local stand-in for an S3 bucket."""

    def __init__(self, root: Path):
        self.root = root

    def write_text(self, key: str, text: str) -> str:
        """Write text to root/key, creating folders as needed. Returns the path written."""
        path = self.root / key

        path.parent.mkdir(parents=True, exist_ok=True)

        path.write_text(text, encoding="utf-8")

        return str(path)

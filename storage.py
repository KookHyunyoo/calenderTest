from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

EVENTS_FILE = Path(__file__).parent / "events.json"

COLORS = {
    "blue": "파랑",
    "green": "초록",
    "orange": "주황",
    "purple": "보라",
    "rose": "분홍",
}


def load_events() -> list[dict[str, Any]]:
    if not EVENTS_FILE.exists():
        return []
    try:
        data = json.loads(EVENTS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_events(events: list[dict[str, Any]]) -> None:
    EVENTS_FILE.write_text(
        json.dumps(events, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def new_event_id() -> str:
    return str(uuid.uuid4())

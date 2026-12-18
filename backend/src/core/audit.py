"""Auditoría: registro inmutable de operaciones relevantes."""

import json
from datetime import datetime, timezone
from pathlib import Path

AUDIT_DIR = Path("D:/Proyectos/yaz-affiliate-ai/backend/audit")
AUDIT_DIR.mkdir(parents=True, exist_ok=True)
AUDIT_FILE = AUDIT_DIR / "audit.log"


def record(action: str, actor: str, detail: dict) -> None:
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "actor": actor,
        "detail": detail,
    }
    with AUDIT_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
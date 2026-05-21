from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional


def ensure_dirs(*dirs: Path) -> None:
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)


def cache_path(cache_dir: Path, barcode: str) -> Path:
    safe = "".join(c for c in barcode if c.isalnum())
    return cache_dir / f"{safe}.json"


def load_cache(cache_dir: Path, barcode: str) -> Optional[dict[str, Any]]:
    p = cache_path(cache_dir, barcode)
    if not p.is_file():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def save_cache(cache_dir: Path, barcode: str, payload: dict[str, Any]) -> Path:
    ensure_dirs(cache_dir)
    p = cache_path(cache_dir, barcode)
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return p

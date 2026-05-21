from __future__ import annotations

import hashlib
from pathlib import Path

import httpx


async def download_product_image(url: str, dest_dir: Path, barcode: str) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    suffix = ".jpg"
    if ".png" in url.lower().split("?")[0]:
        suffix = ".png"
    out = dest_dir / f"{barcode}_{h}{suffix}"

    async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
        r = await client.get(url, headers={"User-Agent": "OutfitApp/0.1 (product lookup demo)"})
        r.raise_for_status()
        out.write_bytes(r.content)
    return out

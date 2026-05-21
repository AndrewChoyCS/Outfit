from __future__ import annotations

from typing import Any

import httpx

from outfit_backend.config import UPCITEMDB_TRIAL_LOOKUP


async def lookup_barcode(barcode: str) -> dict[str, Any]:
    """
    Resolve a UPC/EAN/GTIN via UPCitemdb trial API.
    Trial tier is rate-limited; fine for demos — swap for a paid key / Open GTIN later.
    """
    raw = barcode.strip()
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        r = await client.get(UPCITEMDB_TRIAL_LOOKUP, params={"upc": raw})
        r.raise_for_status()
        data = r.json()

    code = data.get("code")
    if code != "OK":
        return {
            "ok": False,
            "provider_code": code,
            "message": data.get("message", "Lookup failed."),
            "barcode": raw,
            "items": [],
        }

    items_in = data.get("items") or []
    normalized = [_normalize_item(it) for it in items_in]

    return {
        "ok": True,
        "provider_code": code,
        "barcode": raw,
        "total": data.get("total", len(normalized)),
        "items": normalized,
    }


def _normalize_item(it: dict[str, Any]) -> dict[str, Any]:
    images = list(it.get("images") or [])
    offers = list(it.get("offers") or [])
    return {
        "ean": it.get("ean"),
        "upc": it.get("upc"),
        "title": it.get("title"),
        "description": it.get("description"),
        "brand": it.get("brand"),
        "category": it.get("category"),
        "images": images,
        "offers": [
            {
                "merchant": o.get("merchant"),
                "domain": o.get("domain"),
                "title": o.get("title"),
                "link": o.get("link"),
                "price": o.get("price"),
                "currency": o.get("currency"),
            }
            for o in offers[:12]
        ],
    }


def build_garment_caption(item: dict[str, Any]) -> str:
    """Rough caption style compatible with Mobile-VTON inference_custom."""
    title = (item.get("title") or "garment").strip()
    brand = (item.get("brand") or "").strip()
    cat = (item.get("category") or "").strip()
    bits = [f"The clothing item is {title}."]
    if brand:
        bits.append(f"Brand: {brand}.")
    if cat:
        bits.append(f"Category: {cat}.")
    desc = (item.get("description") or "").strip()
    if desc:
        bits.append(desc[:400])
    return " ".join(bits)

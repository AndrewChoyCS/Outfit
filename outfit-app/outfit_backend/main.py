"""
Outfit app API: barcode → product metadata + retailer images → optional Mobile-VTON try-on.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from outfit_backend.config import (
    CACHE_DIR,
    DATA_DIR,
    DEFAULT_PERSON_IMAGE,
    GARMENTS_DIR,
    RESULTS_DIR,
    SKIP_TRYON,
)
from outfit_backend.services.barcode_lookup import (
    build_garment_caption,
    lookup_barcode,
)
from outfit_backend.services.images import download_product_image
from outfit_backend.services.storage import ensure_dirs, load_cache, save_cache
from outfit_backend.services.tryon_runner import run_mobile_vton_tryon

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_dirs(DATA_DIR, CACHE_DIR, GARMENTS_DIR, RESULTS_DIR)
    yield


app = FastAPI(title="Outfit", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TryOnBody(BaseModel):
    barcode: str = Field(..., description="Same barcode used for lookup")
    image_url: Optional[str] = Field(None, description="Product image URL; default first image")
    garment_description: Optional[str] = Field(None, description="Override caption for Mobile-VTON")


@app.get("/api/health")
async def health() -> dict[str, Any]:
    return {
        "ok": True,
        "default_person_image": str(DEFAULT_PERSON_IMAGE),
        "person_image_exists": DEFAULT_PERSON_IMAGE.is_file(),
        "skip_tryon": SKIP_TRYON,
    }


@app.get("/api/lookup/{barcode}")
async def lookup(barcode: str, refresh: bool = False) -> dict[str, Any]:
    if not refresh:
        cached = load_cache(CACHE_DIR, barcode)
        if cached is not None:
            return {"cached": True, **cached}

    result = await lookup_barcode(barcode)
    payload = {"cached": False, **result}
    if result.get("ok"):
        save_cache(CACHE_DIR, barcode, payload)
    return payload


@app.post("/api/try-on")
async def try_on(body: TryOnBody) -> dict[str, Any]:
    cached = load_cache(CACHE_DIR, body.barcode)
    if cached is None or not cached.get("ok"):
        raise HTTPException(
            status_code=400,
            detail="Lookup this barcode first (/api/lookup/{barcode}).",
        )

    items = cached.get("items") or []
    if not items:
        raise HTTPException(status_code=400, detail="No product items for this barcode.")

    item = items[0]
    images = item.get("images") or []
    if not images:
        raise HTTPException(status_code=400, detail="No product images from lookup.")

    url = body.image_url or images[0]
    caption = (
        body.garment_description.strip()
        if body.garment_description
        else build_garment_caption(item)
    )

    cloth_path = await download_product_image(url, GARMENTS_DIR, body.barcode.strip())
    out_file = RESULTS_DIR / "latest_tryon.png"

    await run_mobile_vton_tryon(
        cloth_image=cloth_path,
        garment_description=caption,
        output_path=out_file,
        person_image=DEFAULT_PERSON_IMAGE,
    )

    return {
        "ok": True,
        "output_path": str(out_file),
        "cloth_downloaded": str(cloth_path),
        "garment_description": caption,
        "used_image_url": url,
    }


@app.get("/api/try-on/latest.png")
async def try_on_latest():
    out_file = RESULTS_DIR / "latest_tryon.png"
    if not out_file.is_file():
        raise HTTPException(status_code=404, detail="No try-on output yet.")
    return FileResponse(out_file, media_type="image/png")


app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="ui")

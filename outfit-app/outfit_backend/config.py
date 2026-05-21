"""Paths and defaults for the Outfit app (relative to your Outfit workspace root)."""

from __future__ import annotations

import os
from pathlib import Path

# outfit_backend/config.py → outfit-app → Outfit (workspace root)
OUTFIT_WORKSPACE_ROOT: Path = Path(__file__).resolve().parents[2]

# Hardcoded demo person — swap later for user-uploaded / picker UI (same constant).
DEFAULT_PERSON_IMAGE: Path = (
    OUTFIT_WORKSPACE_ROOT / "Mobile-VTON" / "assets" / "cherry.jpg"
)

MOBILE_VTON_REPO: Path = OUTFIT_WORKSPACE_ROOT / "2026_CVPR_Mobile-VTON"
CHECKPOINT_DIR: Path = MOBILE_VTON_REPO / "Mobile-VTON" / "checkpoint"
INFERENCE_SCRIPT: Path = MOBILE_VTON_REPO / "inference_custom.py"

APP_ROOT: Path = OUTFIT_WORKSPACE_ROOT / "outfit-app"
DATA_DIR: Path = APP_ROOT / "data"
CACHE_DIR: Path = DATA_DIR / "cache"
GARMENTS_DIR: Path = DATA_DIR / "garments"
RESULTS_DIR: Path = DATA_DIR / "results"

# Interpreter that has torch/diffusers (e.g. conda env mobile-mps): `which python` after activate.
TRYON_PYTHON: str = os.environ.get("OUTFIT_TRYON_PYTHON", "python")

# Skip GPU try-on subprocess (still allows barcode lookup UI).
SKIP_TRYON: bool = os.environ.get("OUTFIT_SKIP_TRYON", "").lower() in ("1", "true", "yes")

UPCITEMDB_TRIAL_LOOKUP = "https://api.upcitemdb.com/prod/trial/lookup"

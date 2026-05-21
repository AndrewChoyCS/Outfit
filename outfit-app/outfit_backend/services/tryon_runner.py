from __future__ import annotations

from typing import Optional

import asyncio
import subprocess
from pathlib import Path

from outfit_backend.config import (
    CHECKPOINT_DIR,
    DEFAULT_PERSON_IMAGE,
    INFERENCE_SCRIPT,
    MOBILE_VTON_REPO,
    SKIP_TRYON,
    TRYON_PYTHON,
)


async def run_mobile_vton_tryon(
    *,
    cloth_image: Path,
    garment_description: str,
    output_path: Path,
    person_image: Optional[Path] = None,
) -> None:
    """
    Runs inference_custom.py in a subprocess (blocking GPU work off the event loop).
    Requires OUTFIT_TRYON_PYTHON to point at a conda env that has torch + diffusers.
    """
    if SKIP_TRYON:
        raise RuntimeError(
            "Try-on disabled (OUTFIT_SKIP_TRYON=1). Unset to run Mobile-VTON."
        )

    person = person_image or DEFAULT_PERSON_IMAGE
    if not person.is_file():
        raise FileNotFoundError(f"Person image missing: {person}")
    if not cloth_image.is_file():
        raise FileNotFoundError(f"Garment image missing: {cloth_image}")
    if not INFERENCE_SCRIPT.is_file():
        raise FileNotFoundError(f"inference_custom.py not found: {INFERENCE_SCRIPT}")
    if not CHECKPOINT_DIR.is_dir():
        raise FileNotFoundError(f"Checkpoint dir missing: {CHECKPOINT_DIR}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        TRYON_PYTHON,
        str(INFERENCE_SCRIPT),
        "--person_image",
        str(person),
        "--cloth_image",
        str(cloth_image),
        "--garment_description",
        garment_description,
        "--checkpoint_path",
        str(CHECKPOINT_DIR),
        "--output_path",
        str(output_path),
        "--mixed_precision",
        "fp16",
    ]

    def _run() -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            cmd,
            cwd=str(MOBILE_VTON_REPO),
            capture_output=True,
            text=True,
            timeout=900,
            check=False,
        )

    proc = await asyncio.to_thread(_run)
    if proc.returncode != 0:
        err = proc.stderr or proc.stdout or "(no output)"
        raise RuntimeError(f"Mobile-VTON failed ({proc.returncode}): {err[-4000:]}")

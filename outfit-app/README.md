# Outfit app

Barcode → **online product metadata + retailer images** (via [UPCitemdb trial API](https://www.upcitemdb.com/api/explorer#!/trial/trial_lookup_get)) → optional **Mobile-VTON try-on**.

The demo **hardcodes** the person photo to:

`Mobile-VTON/assets/cherry.jpg`

Swap later by extending `DEFAULT_PERSON_IMAGE` in `outfit_backend/config.py` or adding an upload endpoint.

## Prerequisites

- **Python**: Conda env **`mobile-mps`** (same one as Mobile-VTON) recommended — includes PyTorch/MPS + install the Outfit API deps:

```bash
conda activate mobile-mps
pip install -r outfit-app/requirements.txt
```

Use the env’s **`python`**, not system **`python3`**.

- **Weights**: Mobile-VTON checkpoint under `2026_CVPR_Mobile-VTON/Mobile-VTON/checkpoint/` (see repo `download_weights.py`).

## Run

From `/Users/.../Outfit/outfit-app`:

```bash
conda activate mobile-mps
export OUTFIT_TRYON_PYTHON="$(which python)"
# optional: export OUTFIT_SKIP_TRYON=1   # browse barcodes without GPU try-on

uvicorn outfit_backend.main:app --reload --host 127.0.0.1 --port 8765
```

Open **http://127.0.0.1:8765**

## Limitations / expectations

| Topic | Notes |
|--------|------|
| **Reasonable?** | Yes for a prototype: barcode databases return **many** packaged goods (often groceries); apparel coverage varies. |
| **Trial API** | Rate-limited; not for production traffic. Consider a paid GTIN API later. |
| **Images** | URLs point at retailer/CDN hosts; some block hotlinking — we save bytes server-side after fetch; failures may need another image URL from the grid. |
| **Try-on quality** | Works best with **upper-body apparel** images + clear person photo; soda cans ≠ shirts. |
| **Scanner** | Uses device camera for **UPC/EAN/Code128 + QR**; lighting and focus matter. Manual entry always works. |

## API

- `GET /api/health` — paths + whether try-on is skipped  
- `GET /api/lookup/{barcode}` — cached JSON under `data/cache/`  
- `GET /api/lookup/{barcode}?refresh=true` — bypass cache  
- `POST /api/try-on` — `{ "barcode", "image_url?", "garment_description?" }`  
- `GET /api/try-on/latest.png` — last rendered result  

Gitignored artifacts: `data/cache/*.json`, `data/garments/*`, `data/results/*`.

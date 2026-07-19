import json
from typing import List
from app.config import CONTROLS_FILE
from app.schemas import Control

def load_controls() -> List[Control]:
    if not CONTROLS_FILE.exists():
        raise FileNotFoundError(f"controls.json not found at {CONTROLS_FILE}")

    with open(CONTROLS_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)

    if not isinstance(raw, list):
        raise ValueError("controls.json must contain a JSON array")

    return [Control(**item) for item in raw]
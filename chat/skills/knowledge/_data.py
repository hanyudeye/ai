import json
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[3] / "data"


@lru_cache(maxsize=None)
def load_json(filename):
    path = DATA_DIR / filename
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)

"""Colour ramps sampled from open satellite imagery (``scripts/make_ramps.py`` writes ``ramps.json``)."""
import base64
import json
from functools import lru_cache
from pathlib import Path

import numpy as np


@lru_cache(maxsize=1)
def catalogue():
    return json.loads((Path(__file__).parent / "ramps.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def tables():
    """``{id: (256, 3) floats from 0 to 1}``."""
    return {r["id"]: np.frombuffer(base64.b64decode(r["rgb"]), np.uint8).reshape(256, 3).astype(np.float32) / 255
            for r in catalogue()["ramps"]}

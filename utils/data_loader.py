"""Loading of external test data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> Any:
    """Load and return the parsed contents of a UTF-8 JSON file."""
    with path.open(encoding="utf-8") as file:
        return json.load(file)

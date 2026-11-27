"""Local JSON storage for saved comparison runs.

Storage is strictly local: a JSON file under XDG data home (default
~/.local/share/ai-cost-calculator). No network, no accounts, no keys.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any


def _data_dir() -> str:
    return os.environ.get(
        "XDG_DATA_HOME",
        os.path.join(os.path.expanduser("~"), ".local", "share"),
    )


def storage_path() -> str:
    return os.path.join(_data_dir(), "ai-cost-calculator", "runs.json")


def load_runs(path: str | None = None) -> list[dict[str, Any]]:
    """Load saved runs, returning an empty list if nothing is stored."""
    target = path or storage_path()
    if not os.path.exists(target):
        return []
    try:
        with open(target, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (json.JSONDecodeError, OSError):
        return []
    if isinstance(data, list):
        return data
    return []


def save_run(result: dict[str, Any], inputs: dict[str, Any],
             path: str | None = None) -> str:
    """Append a comparison result with inputs and timestamp; return path."""
    target = path or storage_path()
    os.makedirs(os.path.dirname(target), exist_ok=True)
    runs = load_runs(target)
    runs.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "inputs": inputs,
        "result": result,
    })
    with open(target, "w", encoding="utf-8") as handle:
        json.dump(runs, handle, indent=2)
    return target

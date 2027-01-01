"""Read this repository's GitHub workflows."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

_WORKFLOW_DIR = Path(__file__).resolve().parents[4] / ".github" / "workflows"


def load_workflow(name: str) -> dict[Any, Any]:
    """The parsed workflow file; YAML reads its ``on`` key as ``True``."""
    loaded: dict[Any, Any] = yaml.safe_load(
        (_WORKFLOW_DIR / name).read_text(encoding="utf-8")
    )
    return loaded

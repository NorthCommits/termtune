from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT: Path = Path(__file__).resolve().parents[2]

load_dotenv(REPO_ROOT / ".env", override=False)

DATA_DIR: Path = REPO_ROOT / "data"
RESULTS_DIR: Path = REPO_ROOT / "results"
DATA_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

SEED: int = 13


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if value is None or value == "":
        raise OSError(
            f"Required environment variable not set: {name}. "
            f"Put it in the repo-root .env (see .env.example)."
        )
    return value

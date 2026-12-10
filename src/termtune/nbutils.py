from __future__ import annotations

import importlib.metadata as im
import platform
import subprocess
import sys

from termtune.config import REPO_ROOT, SEED

_PACKAGES_OF_INTEREST: tuple[str, ...] = (
    "mlx",
    "mlx-lm",
    "huggingface-hub",
    "python-dotenv",
    "jupytext",
    "nbformat",
    "nbconvert",
    "pytest",
    "ruff",
    "pyright",
)


def _git_hash() -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "<no-git>"


def _pkg_version(name: str) -> str:
    try:
        return im.version(name)
    except im.PackageNotFoundError:
        return "<not installed>"


def env_banner() -> None:
    print(f"Python      : {sys.version.split()[0]}")
    print(f"Platform    : {platform.platform()} / {platform.machine()}")
    print(f"Git commit  : {_git_hash()}")
    print(f"Seed        : {SEED}")
    print("Packages    :")
    for pkg in _PACKAGES_OF_INTEREST:
        print(f"  {pkg:<18} {_pkg_version(pkg)}")

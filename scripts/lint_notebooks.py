from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import nbformat

REPO_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS_DIR = REPO_ROOT / "notebooks"

TITLE_FIELDS = ("notebook", "plan task", "date", "status", "inputs", "outputs")
REQUIRED_HEADINGS = ("Question", "Method", "Cases", "Limitations")
CONCLUSION_HEADING = "Conclusions and decisions"
HANDOFF_HEADING = "Hand-off"

API_KEY_PATTERN = re.compile(
    r"(hf_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_\-]{20,}|AKIA[0-9A-Z]{16}|gsk_[A-Za-z0-9]{20,})"
)


def _cell_tags(cell: Any) -> set[str]:
    meta = cell.get("metadata", {}) or {}
    return set(meta.get("tags", []) or [])


def _is_heading(cell: Any, heading: str) -> bool:
    if cell.cell_type != "markdown":
        return False
    first_line = (cell.source or "").strip().splitlines()[0] if cell.source else ""
    return heading.lower() in first_line.lower().lstrip("# ").strip()


def _contains(cell: Any, needle: str) -> bool:
    if cell.cell_type != "markdown":
        return False
    return needle.lower() in (cell.source or "").lower()


def lint_notebook(path: Path) -> list[str]:
    errors: list[str] = []
    nb = nbformat.read(path, as_version=4)
    cells = nb.cells
    if not cells:
        return [f"{path}: notebook is empty"]

    title_cell = cells[0]
    if title_cell.cell_type != "markdown":
        errors.append(f"{path}: first cell is not markdown")
    else:
        lower = (title_cell.source or "").lower()
        for field in TITLE_FIELDS:
            if field not in lower:
                errors.append(f"{path}: title cell missing field '{field}'")

    for heading in REQUIRED_HEADINGS:
        if not any(_is_heading(c, heading) for c in cells):
            errors.append(f"{path}: missing required heading '{heading}'")

    md_cells = [c for c in cells if c.cell_type == "markdown"]
    if len(md_cells) < 2:
        errors.append(f"{path}: fewer than two markdown cells")
    else:
        if not _is_heading(md_cells[-1], HANDOFF_HEADING):
            errors.append(f"{path}: last markdown cell must head '{HANDOFF_HEADING}'")
        if not _is_heading(md_cells[-2], CONCLUSION_HEADING):
            errors.append(f"{path}: second-to-last markdown cell must head '{CONCLUSION_HEADING}'")

    seen_what_it_means = False
    for i, cell in enumerate(cells):
        if cell.cell_type != "code":
            continue
        tags = _cell_tags(cell)
        if tags & {"setup", "command-only"}:
            continue
        nxt = cells[i + 1] if i + 1 < len(cells) else None
        if nxt is None or not _contains(nxt, "What we see"):
            errors.append(
                f"{path}: code cell {i} must be followed by a 'What we see' markdown cell"
            )
    if any(_contains(c, "What it means") for c in cells):
        seen_what_it_means = True
    if not seen_what_it_means:
        errors.append(f"{path}: no 'What it means' cell found")

    for i, cell in enumerate(cells):
        if cell.cell_type != "code":
            continue
        for out in cell.get("outputs", []) or []:
            if out.get("output_type") == "error":
                errors.append(f"{path}: code cell {i} has a stored error output")
                break

    expected = 1
    for i, cell in enumerate(cells):
        if cell.cell_type != "code":
            continue
        tags = _cell_tags(cell)
        if "silent" in tags:
            continue
        ec = cell.get("execution_count")
        if ec is None:
            errors.append(f"{path}: code cell {i} has no execution_count (not run)")
        elif ec != expected:
            errors.append(
                f"{path}: code cell {i} execution_count {ec} out of order (expected {expected})"
            )
        if ec is not None:
            expected = ec + 1
        if not (cell.get("outputs") or []):
            errors.append(f"{path}: code cell {i} has empty outputs (tag 'silent' to allow)")

    for i, cell in enumerate(cells):
        text = cell.get("source", "")
        if isinstance(text, list):
            text = "".join(text)
        if API_KEY_PATTERN.search(text):
            errors.append(f"{path}: cell {i} source contains an API-key-shaped string")
        for out in cell.get("outputs", []) or []:
            payload = out.get("text", "") or ""
            if isinstance(payload, list):
                payload = "".join(payload)
            data = out.get("data", {}) or {}
            for v in data.values():
                if isinstance(v, str):
                    payload += v
            if API_KEY_PATTERN.search(payload):
                errors.append(f"{path}: cell {i} output contains an API-key-shaped string")

    if path.stat().st_size > 2 * 1024 * 1024:
        errors.append(f"{path}: file over 2 MB")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="Specific notebook paths (default: every *.ipynb under notebooks/)",
    )
    args = ap.parse_args()
    targets: list[Path] = list(args.paths) if args.paths else sorted(NOTEBOOKS_DIR.glob("*.ipynb"))
    if not targets:
        print(f"[lint] no notebooks under {NOTEBOOKS_DIR}")
        return 0

    all_errors: list[str] = []
    for nb_path in targets:
        all_errors.extend(lint_notebook(nb_path))
    if all_errors:
        for err in all_errors:
            print(err)
        return 1
    print(f"[lint] OK - {len(targets)} notebook(s) pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())

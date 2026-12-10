from __future__ import annotations

import argparse
import ast
import io
import sys
import tokenize
from collections.abc import Iterable
from pathlib import Path

import nbformat

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOTS = (REPO_ROOT / "src", REPO_ROOT / "scripts", REPO_ROOT / "tests")
NOTEBOOKS_DIR = REPO_ROOT / "notebooks"

ALLOWED_COMMENT_PREFIX = "# why:"


FORBIDDEN_RANGES: tuple[tuple[int, int], ...] = (
    (0x2190, 0x21FF),
    (0x2300, 0x23FF),
    (0x2600, 0x26FF),
    (0x2700, 0x27BF),
    (0x1F300, 0x1FAFF),
    (0xFE00, 0xFE0F),
    (0x1F1E6, 0x1F1FF),
)


def _is_forbidden_codepoint(cp: int) -> bool:
    return any(lo <= cp <= hi for lo, hi in FORBIDDEN_RANGES)


def _scan_for_emoji(text: str, where: str) -> list[str]:
    errors: list[str] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for ch in line:
            if _is_forbidden_codepoint(ord(ch)):
                errors.append(
                    f"{where}:{line_no}: emoji/symbol U+{ord(ch):04X} ({ch!r}) not allowed"
                )
                break
    return errors


def _docstring_errors(tree: ast.AST, where: str) -> list[str]:
    errors: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Module | ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            body = getattr(node, "body", [])
            if (
                body
                and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)
            ):
                kind = type(node).__name__
                line = getattr(body[0], "lineno", getattr(node, "lineno", 0))
                errors.append(f"{where}:{line}: docstring on {kind} not allowed")
    return errors


def _comment_errors(source: str, where: str) -> list[str]:
    errors: list[str] = []
    try:
        tokens = list(tokenize.tokenize(io.BytesIO(source.encode("utf-8")).readline))
    except tokenize.TokenError as exc:
        return [f"{where}: tokenize failed ({exc!r})"]
    for tok in tokens:
        if tok.type != tokenize.COMMENT:
            continue
        body = tok.string.strip()
        if body.startswith("#!"):
            continue
        if body.startswith("# noqa") or body.startswith("#noqa"):
            continue
        if body.startswith("# type:") or body.startswith("#type:"):
            continue
        if body.lower().startswith(ALLOWED_COMMENT_PREFIX):
            continue
        line = tok.start[0]
        errors.append(f"{where}:{line}: comment not starting with '# why:' not allowed: {body!r}")
    return errors


def check_python_source(path: Path) -> list[str]:
    source = path.read_text()
    errors: list[str] = []
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return [f"{path}: syntax error ({exc})"]
    errors.extend(_docstring_errors(tree, str(path)))
    errors.extend(_comment_errors(source, str(path)))
    errors.extend(_scan_for_emoji(source, str(path)))
    return errors


def check_notebook(path: Path) -> list[str]:
    nb = nbformat.read(path, as_version=4)
    errors: list[str] = []
    for idx, cell in enumerate(nb.cells):
        if cell.cell_type != "code":
            continue
        src = cell.source or ""
        if isinstance(src, list):
            src = "".join(src)
        where = f"{path}#cell{idx}"
        try:
            tree = ast.parse(src)
        except SyntaxError as exc:
            errors.append(f"{where}: syntax error ({exc})")
            continue
        errors.extend(_docstring_errors(tree, where))
        errors.extend(_comment_errors(src, where))
        errors.extend(_scan_for_emoji(src, where))
    return errors


def _iter_py_files(roots: Iterable[Path]) -> Iterable[Path]:
    for root in roots:
        if not root.exists():
            continue
        yield from sorted(root.rglob("*.py"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*", type=Path)
    args = ap.parse_args()

    py_targets: list[Path] = []
    nb_targets: list[Path] = []
    if args.paths:
        for p in args.paths:
            if p.suffix == ".ipynb":
                nb_targets.append(p)
            elif p.suffix == ".py":
                py_targets.append(p)
    else:
        py_targets = list(_iter_py_files(DEFAULT_ROOTS))
        if NOTEBOOKS_DIR.exists():
            nb_targets = sorted(NOTEBOOKS_DIR.glob("*.ipynb"))

    all_errors: list[str] = []
    for p in py_targets:
        all_errors.extend(check_python_source(p))
    for p in nb_targets:
        all_errors.extend(check_notebook(p))

    if all_errors:
        for err in all_errors:
            print(err)
        return 1
    n = len(py_targets) + len(nb_targets)
    print(f"[style] OK - {n} file(s) pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())

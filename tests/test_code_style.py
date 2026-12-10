from __future__ import annotations

from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

from check_code_style import check_notebook, check_python_source

CLEAN_PY = (
    "from __future__ import annotations\n"
    "\n"
    "\n"
    "def add(x: int, y: int) -> int:\n"
    "    # why: non-obvious constraint example\n"
    "    return x + y\n"
)

PY_WITH_MODULE_DOCSTRING = (
    '"""module docstring"""\n'
    "from __future__ import annotations\n"
    "\n"
    "\n"
    "def add(x: int, y: int) -> int:\n"
    "    return x + y\n"
)

PY_WITH_FUNCTION_DOCSTRING = (
    "from __future__ import annotations\n"
    "\n"
    "\n"
    "def add(x: int, y: int) -> int:\n"
    '    """adds two ints"""\n'
    "    return x + y\n"
)

PY_WITH_BARE_COMMENT = (
    "from __future__ import annotations\n"
    "\n"
    "\n"
    "def add(x: int, y: int) -> int:\n"
    "    # just add them\n"
    "    return x + y\n"
)

PY_WITH_EMOJI = "from __future__ import annotations\n\nx = 'ok " + chr(0x1F600) + "'\n"

PY_WITH_ARROW = "from __future__ import annotations\n\nmsg = 'EN " + chr(0x2192) + " NL'\n"


def _write(tmp_path: Path, name: str, src: str) -> Path:
    path = tmp_path / name
    path.write_text(src)
    return path


def test_clean_source_passes(tmp_path: Path) -> None:
    errors = check_python_source(_write(tmp_path, "clean.py", CLEAN_PY))
    assert errors == []


def test_module_docstring_flagged(tmp_path: Path) -> None:
    errors = check_python_source(_write(tmp_path, "m.py", PY_WITH_MODULE_DOCSTRING))
    assert any("docstring" in e.lower() for e in errors), errors


def test_function_docstring_flagged(tmp_path: Path) -> None:
    errors = check_python_source(_write(tmp_path, "f.py", PY_WITH_FUNCTION_DOCSTRING))
    assert any("docstring" in e.lower() for e in errors), errors


def test_bare_comment_flagged(tmp_path: Path) -> None:
    errors = check_python_source(_write(tmp_path, "c.py", PY_WITH_BARE_COMMENT))
    assert any("comment" in e.lower() for e in errors), errors


def test_why_comment_allowed(tmp_path: Path) -> None:
    errors = check_python_source(_write(tmp_path, "w.py", CLEAN_PY))
    assert errors == []


def test_emoji_flagged(tmp_path: Path) -> None:
    errors = check_python_source(_write(tmp_path, "e.py", PY_WITH_EMOJI))
    assert any("emoji" in e.lower() or "symbol" in e.lower() for e in errors), errors


def test_arrow_symbol_flagged(tmp_path: Path) -> None:
    errors = check_python_source(_write(tmp_path, "a.py", PY_WITH_ARROW))
    assert any("emoji" in e.lower() or "symbol" in e.lower() for e in errors), errors


def _notebook_with_bad_cell(tmp_path: Path) -> Path:
    nb = new_notebook()
    arrow = chr(0x2192)
    nb.cells = [
        new_markdown_cell("# title"),
        new_code_cell(f'# just add them\nx = "EN {arrow} NL"'),
    ]
    path = tmp_path / "nb.ipynb"
    nbformat.write(nb, path)
    return path


def test_notebook_code_cell_flagged_for_bare_comment_and_symbol(tmp_path: Path) -> None:
    errors = check_notebook(_notebook_with_bad_cell(tmp_path))
    joined = "\n".join(errors).lower()
    assert "comment" in joined
    assert "emoji" in joined or "symbol" in joined

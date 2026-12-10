from __future__ import annotations

from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook, new_output

from lint_notebooks import lint_notebook

TITLE_SOURCE = (
    "# 00_fixture.ipynb\n\n"
    "- Notebook: 00_fixture\n"
    "- Plan task: fixture\n"
    "- Date: 2026-12-10\n"
    "- Status: draft\n"
    "- Inputs: none\n"
    "- Outputs: none\n"
)


def _compliant_notebook(tmp_path: Path) -> Path:
    nb = new_notebook()
    setup = new_code_cell("print('ok')")
    setup["metadata"] = {"tags": ["setup"]}
    setup["execution_count"] = 1
    setup["outputs"] = [new_output("stream", name="stdout", text="ok\n")]

    body = new_code_cell("x = 2\nprint(x)")
    body["execution_count"] = 2
    body["outputs"] = [new_output("stream", name="stdout", text="2\n")]

    nb.cells = [
        new_markdown_cell(TITLE_SOURCE),
        setup,
        new_markdown_cell("## Question\n\nHypothesis."),
        new_markdown_cell("## Method\n\nSteps."),
        body,
        new_markdown_cell("**What we see:** the value is 2."),
        new_markdown_cell("**What it means:** addition works."),
        new_markdown_cell("## Cases\n\nOne example."),
        new_markdown_cell("## Limitations\n\nFixture only."),
        new_markdown_cell("## Conclusions and decisions\n\n- all good"),
        new_markdown_cell("## Hand-off\n\nNothing downstream."),
    ]
    path = tmp_path / "compliant.ipynb"
    nbformat.write(nb, path)
    return path


def _broken_notebook(tmp_path: Path) -> Path:
    nb = new_notebook()
    body = new_code_cell("1 / 0")
    body["execution_count"] = 1
    body["outputs"] = [
        new_output(
            "error",
            ename="ZeroDivisionError",
            evalue="division by zero",
            traceback=[],
        )
    ]

    nb.cells = [
        new_markdown_cell("# missing title fields"),
        body,
        new_markdown_cell("## Conclusions and decisions"),
        new_markdown_cell("## Hand-off"),
    ]
    path = tmp_path / "broken.ipynb"
    nbformat.write(nb, path)
    return path


def test_lint_passes_compliant_notebook(tmp_path: Path) -> None:
    errors = lint_notebook(_compliant_notebook(tmp_path))
    assert errors == [], f"expected clean notebook, got: {errors}"


def test_lint_flags_missing_what_we_see_and_error_outputs(tmp_path: Path) -> None:
    errors = lint_notebook(_broken_notebook(tmp_path))
    joined = "\n".join(errors)
    assert "What we see" in joined
    assert "error output" in joined
    assert "missing required heading 'Question'" in joined
    assert "missing field" in joined

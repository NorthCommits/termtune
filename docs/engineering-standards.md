# Engineering standards

Applies to all code in `src/`, `scripts/`, `tests/` and the code cells of notebooks.
Goal: clean, well-structured, thought-out code that a reviewer can read once and
trust. Think first, then write.

## 1. Think before coding (every task)

Before writing any code for a task, write a short **approach note** at the top of
the task's entry in `docs/decisions.md` (10 to 20 lines, no more):
- the problem in one sentence and what "done" means;
- the data flow: inputs, transformations, outputs (file paths and schemas);
- the module and function breakdown, with signatures;
- two or more alternatives considered and why one was chosen;
- failure modes and edge cases, and how each is handled or tested;
- which library APIs will be used and where they were verified (section 4).
Only then write the tests, then the code. If the plan's interfaces need to change,
say so in the note and in your report; do not drift silently.

## 2. Structure

- One responsibility per module and per function. Functions short enough to read
  without scrolling; prefer pure functions; I/O (files, network, model calls) only
  at the edges, behind small adapters that tests can replace.
- Typed everywhere: full type hints on public functions, `dataclass(frozen=True)`
  or similar for records, `Literal` for closed sets. No bare dicts as records when a
  dataclass would do. Type checker (pyright or mypy) passes.
- Configuration in `config.py` only. No magic numbers or paths inline; no mutable
  globals; seeds passed explicitly.
- Errors are explicit: raise specific exceptions with actionable messages; never
  swallow exceptions; never return silent defaults that hide failures (a failed
  generation is a recorded failure, see the plan).
- Logging via `logging`, not `print`, in library code. Notebooks may print results.
- Names and types carry the meaning. Code explains itself through clear names,
  small functions and type hints.
- NO docstrings anywhere (modules, classes, functions, tests).
- NO comments by default. The only permitted comment is a single line starting with
  `# why:` that records a non-obvious constraint or trade-off a reader would
  otherwise get wrong. Never comment what the code does, never leave section
  banners, TODOs, or commented-out code.
- NO emojis or decorative symbols in code, strings, log messages, test names, or
  notebook cells and prose. Plain text only.
- Explanations live outside the code: heuristics, limits and design reasons go in
  the notebook markdown and `docs/decisions.md`.
- No dead code, no commented-out code, no duplicated logic (extract it). No
  speculative features: build what the plan asks, no more.
- Formatting and linting with `ruff` (format + lint); pre-commit hook runs them.
- `scripts/check_code_style.py` enforces the no-docstring, `# why:`-only comment and
  no-emoji rules over `src/`, `scripts/`, `tests/` and notebook code cells.

## 3. Tests

- Test-first for deterministic code. Unit tests run offline and fast (no network, no
  model downloads, no Groq calls); use small fixtures and stub adapters.
- Test names state behaviour. Assert exact values from the spec. Cover edge cases:
  empty input, very long input, Unicode (Dutch diacritics), numbers and units.
- Integration or slow tests are marked (`@pytest.mark.slow`, `@pytest.mark.network`)
  and excluded from the default run.
- Randomness is seeded; tests are deterministic.

## 4. Verify library APIs before using them (Context7)

Libraries used here change quickly (especially `mlx-lm`, `unbabel-comet`, `spacy`
models, `groq`, `huggingface_hub`, `datasets`, `jupytext`). Do not code against
remembered APIs.
- Use the Context7 MCP server if it is configured: resolve the library id, then
  fetch the relevant docs for the exact function or CLI you are about to use, and
  prefer the version pinned in `pyproject.toml`.
- If Context7 is not available, say so once, then read the official docs or the
  installed package's source/`--help`. Never guess a flag or signature.
- Record in the approach note: library, version, and the API surface verified.
- Pin versions in `pyproject.toml` / lockfile. Note any breaking-change surprise
  in `docs/decisions.md`.

To add Context7 to Claude Code if missing (owner runs this once in a terminal):
`claude mcp add context7 -- npx -y @upstash/context7-mcp`

## 5. Skills and tools to use

Use these deliberately, not decoratively:
- `superpowers:test-driven-development` for every deterministic module.
- `superpowers:systematic-debugging` for any failing test or unexpected result,
  before changing code.
- `superpowers:verification-before-completion` before claiming a task is done:
  run the commands, read the output, then report.
- `superpowers:requesting-code-review` and `engineering:code-review` on the finished
  task diff before committing; fix real findings, note the rest.
- `engineering:testing-strategy` when designing tests for the evaluation suite.
- `engineering:documentation` for READMEs, REPRODUCE.md and the model card.
- `engineering:tech-debt` once at the end of Task 9 for a short cleanup list.
- `frontend-design` only for the Task 10 demo.
Plugins and MCP servers beyond these are allowed when they clearly help (for
example Context7 for docs); record any use that changed a decision.

## 6. Quality gates before every commit

All must pass, and the commit message says so:
1. `ruff format --check`, `ruff check` and `scripts/check_code_style.py`
2. type checker
3. `pytest` (default run) green
4. `scripts/lint_notebooks.py` green and the task notebook executes top to bottom
5. self-review of the diff against this document and the task's plan text

Commits are small and focused, conventional-commit style (`feat:`, `fix:`, `test:`,
`docs:`, `chore:`), one logical change each; a task may span several commits.

## 7. Review checklist (lead and builder)
- Was an approach note written before the code, and does the code match it?
- Is each function single-purpose and typed, with no docstrings, no stray comments, no emojis?
- Are errors and failures explicit and tested?
- Were library APIs verified, with versions recorded?
- Are there duplicated blocks, dead code, or inline constants to remove?
- Do gates 1 to 5 pass on a clean checkout?

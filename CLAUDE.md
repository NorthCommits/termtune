# CLAUDE.md — TermTune working rules

Read `docs/decisions.md` first; it is the running record of every choice made.

## Where to find things
- Design: `docs/design.md`
- Evaluation protocol (frozen): `docs/eval-protocol.md`,
  hash in `docs/eval-freeze.txt`
- Notebook standards: `docs/notebook-standards.md`
- Engineering standards: `docs/engineering-standards.md`
- Plan: `docs/superpowers/plans/2026-12-10-termtune.md`
- Code: `src/termtune/` (tested); notebooks narrate and show results;
  scripts under `scripts/` are thin CLI entry points.

## Global constraints (verbatim from the plan)

- Language pair: English to Dutch (nl) only. Spanish is a stretch goal, not in
  this plan.
- Training and inference on Apple Silicon via MLX; machine is a MacBook M4 Pro
  with 24 GB unified memory. Never rely on cloud GPUs or paid APIs.
- Secrets live in the repo-root `.env` (gitignored): `HF_TOKEN`
  (Hugging Face, for gated model downloads) and `GROQ_API_KEY`. Load with
  `python-dotenv` in `config.py`; never print, log, echo, or commit them,
  never read `.env` into notebook output, and never `cat` it. Only LLM access
  is the free Groq key. Cache every response on disk.
- Do not use UMLS, SNOMED or MedDRA data (licensed).
- Data: EMEA from OPUS (cite Tiedemann 2012); its licence is listed as unknown,
  so treat as research use. Gemma-based models are under the Gemma licence.
- No test-set leakage: test keys never appear in train/dev; hyperparameters and
  early stopping use dev only.
- `docs/eval-protocol.md` is committed and its hash recorded in
  `docs/eval-freeze.txt` before any model is scored. Later changes need a dated
  amendment at its bottom.
- Headline metric: term success rate on EPAR-fresh, unseen documents, reported
  for "no glossary" and "proper glossary", with paired bootstrap 95% CI grouped
  by document.
- Record every significant choice in `docs/decisions.md` (date, choice, reason,
  alternatives).
- Follow `docs/engineering-standards.md`: write an approach note in
  `docs/decisions.md` BEFORE coding each task; typed, single-responsibility, no
  dead code; verify library APIs via Context7 (or official docs if unavailable)
  before using them and record versions; use the skills listed there; all
  quality gates (ruff, type check, pytest, notebook lint, diff self-review)
  pass before each commit. Deterministic code is test-first.
- The owner cannot read Dutch: never claim a quality result from eyeballing
  output.
- Code style (owner's rule): no docstrings, no comments except one-line
  `# why:`, no emojis or decorative symbols anywhere in code or notebook code
  cells. Names, types and small functions explain the code; reasons go in
  notebooks and `docs/decisions.md`. Enforced by
  `scripts/check_code_style.py`.
- Every task also delivers its notebook (`notebooks/NN_*.ipynb`, mapping in
  `docs/notebook-standards.md §7`) written to `docs/notebook-standards.md`:
  question, method, outputs, "What we see", "What it means", cases,
  limitations, conclusions. Logic stays in `src/` and is tested; notebooks
  narrate and show. `scripts/lint_notebooks.py` must pass before each commit.

## Hard rules

- **Never touch test data during development.** `data/processed/test.jsonl`
  and `data/processed/epar_fresh.jsonl` are off-limits until Task 9. Dev and
  stress sets are the only sets allowed for iteration.
- **Never claim Dutch quality by eye.** Use the metrics in
  `docs/eval-protocol.md`; if evidence is insufficient, say so.
- **Never print or paste `.env` or token values.** Load only via `config.py`.

## Quick commands

```bash
uv sync --extra dev
uv run pytest -q
uv run python scripts/lint_notebooks.py
uv run scripts/run_notebooks.sh  # heavy: executes every notebook headlessly
```

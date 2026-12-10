# TermTune: decisions log

Each entry: ISO date, choice, reason, alternatives considered. Append-only.

---

## 2026-12-10 — Task 0: Scaffold, environment, MLX smoke test

### Approach note (written before coding)

**Problem.** Stand up a reproducible Python 3.12 / uv project for TermTune:
typed `src/termtune` package, a seeded `config` module, HF auth helper, MLX
smoke test proving a 4-bit translation-tuned Gemma loads and translates on this
Mac, notebook lint tooling, and a frozen hash of the evaluation protocol.
"Done" means: every quality gate from `docs/engineering-standards.md §6` passes
locally, `notebooks/00_environment.ipynb` executes top-to-bottom with real MLX
output, and `docs/eval-freeze.txt` records the git hash of the commit that
contains `docs/eval-protocol.md`.

**Data flow.**
- Input: repo-root `.env` (gitignored) with `HF_TOKEN` and `GROQ_API_KEY`;
  installed models pulled by `huggingface_hub` into the default cache.
- Transformations: `config` reads env, exposes `Path` constants and
  `require_env`; `scripts/smoke_mlx.py` loads
  `mlx-community/translategemma-4b-it-4bit` via `mlx_lm.load`, applies the
  model's own chat template, calls `mlx_lm.generate`, captures
  `mx.get_peak_memory()`.
- Outputs: `data/` and `results/` directories (created on import); a line of
  Dutch text + peak memory printed to stdout; `notebooks/00_environment.ipynb`
  with embedded run record.

**Module and function breakdown.**
- `src/termtune/config.py`
  - `DATA_DIR: Path` and `RESULTS_DIR: Path` (created on import, resolved from
    repo root, never from CWD).
  - `SEED: int = 13`.
  - `require_env(name: str) -> str`: returns env var; raises
    `EnvironmentError(f"Required environment variable not set: {name}")` on
    miss (never logs or echoes the value).
- `src/termtune/nbutils.py`
  - `env_banner() -> None`: prints Python, key package versions, git hash,
    platform, and `config.SEED`.
- `scripts/smoke_mlx.py`: one script, loads model, prints a translation + peak
  memory GB. Exits non-zero on failure.
- `scripts/lint_notebooks.py`: walks `notebooks/*.ipynb`, enforces the checks
  in `docs/notebook-standards.md §6`. Exit 0 on pass, 1 on fail.
- `scripts/run_notebooks.sh`: `jupyter nbconvert --to notebook --execute` loop.

**Alternatives considered.**
- **Package manager:** `uv` (chosen; plan mandates) vs `pip-tools` / `poetry`.
  `uv` is the plan's call and resolves fast enough that lockfile churn is low.
- **Type checker:** `pyright` (chosen) vs `mypy`. Pyright has better
  out-of-the-box inference for modern typing and is the default in VSCode.
  Recorded for later tasks: if CI friction appears, switch to `mypy --strict`.
- **MLX smoke model:** `translategemma-4b-it-4bit` (chosen per plan) vs a
  smaller `gemma-3-1b-it-4bit`. The plan specifies the 4B TranslateGemma
  explicitly; loading it also validates the gated-license path end-to-end.
- **Chat-template format for TranslateGemma:** pass a structured message with
  `source_lang_code` / `target_lang_code` fields (per discussion on
  `google/translategemma-4b-it` and the 27B MLX build's example); fall back to
  the tokenizer's default rendering if the structured form raises. Exact
  template as rendered is captured in the smoke-test output.
- **Notebook lint impl:** hand-written `nbformat` walker (chosen) vs
  `nbqa` + plugins. Hand-written is smaller than wiring an nbqa stack, and we
  only need six concrete rules.

**Failure modes and mitigations.**
- Gated download blocked → smoke script prints the model-page URL and exits 1
  with a clear message (no token echo).
- MLX unavailable (non-Apple-Silicon) → script catches `ImportError`, exits 1
  with a clear message; CI (if ever added) will skip via marker.
- Peak memory over 24 GB → script prints a warning; test asserts a soft ceiling
  of 12 GB for the 4-bit 4B build.
- `.env` leakage into notebook / logs → `require_env` message never includes
  the variable's value; `env_banner` prints only versions / hash, never env
  contents; `scripts/lint_notebooks.py` scans cells for API-key-shaped strings.

**Library APIs used and where verified** (Context7 MCP on 2026-12-10).
- `mlx_lm.load`, `mlx_lm.generate`, `stream_generate`, `GenerationResponse.peak_memory`,
  `mlx.get_peak_memory()` — verified via Context7 `/ml-explore/mlx-lm`.
- `huggingface_hub.whoami(token=...)` — verified via Context7
  `/huggingface/huggingface_hub`.
- `jupytext --set-formats ipynb,py:percent`, `jupytext --sync` — verified via
  Context7 `/jupytext/jupytext`. Project-wide pairing via `jupytext.toml` at
  the `notebooks/` root.
- TranslateGemma chat template details found only via web (the
  `mlx-community/translategemma-4b-it-4bit` model card is not indexed in
  Context7); the smoke script therefore prefers the model's own
  `tokenizer.apply_chat_template` on a structured message, with a plain-text
  fallback, and prints the rendered prompt for the record.

**Context7 status.** Available (verified via `mcp__context7__resolve-library-id`
for mlx-lm, huggingface_hub, and jupytext). API surfaces above recorded with
their library IDs.

### Decisions

- **2026-12-10 — Python 3.12 + uv + pyright.** uv chosen for the project per
  the plan; pyright for type checking (fast, modern inference).
- **2026-12-10 — Deferred-install strategy.** Only Task-0 deps are installed
  now (`python-dotenv`, `huggingface_hub`, `mlx`, `mlx-lm`, `ipykernel`,
  `jupyter`, `nbformat`, `nbconvert`, `jupytext`, `pytest`, `ruff`, `pyright`,
  `pre-commit`). Heavy / task-local deps (`sacrebleu`, `unbabel-comet`,
  `spacy` + `nl_core_news_sm`, `groq`, `datasets`) are pinned in the project
  but marked as optional dependency groups so Task 0 does not pay for them.
  Reason: lazy install, smaller cold-start, each task installs what it uses.
  Alternatives considered: single `uv sync` of the full stack (slow, breaks if
  any heavy wheel has a build issue); split pyproject per stage (overkill).
- **2026-12-10 — Notebook pairing.** `jupytext.toml` at `notebooks/` pins
  `formats = "ipynb,py:percent"`. Alternatives: per-notebook metadata (extra
  ceremony for 11 notebooks).
- **2026-12-10 — `config.DATA_DIR` / `RESULTS_DIR` absolute to repo root.**
  Computed from `__file__`, not `Path.cwd()`, so scripts and notebooks pick the
  same location whatever directory they run from. Both are created on import
  (idempotent). Alternative: lazy creation per-caller — rejected, too easy to
  forget.
- **2026-12-10 — `require_env` raises `EnvironmentError`, message names only
  the variable.** Alternatives: `KeyError` (less clear), silent default
  (forbidden by standards §2). Message never includes the value.

### MLX smoke test record

- Model: `mlx-community/translategemma-4b-it-4bit`.
- HF account verified: `DieProxy` (printed only the name, not the token).
- Prompt template: the plain-text `(en)` / `(nl)` template rendered by
  `tokenizer.apply_chat_template` after the structured message form was
  rejected by the 4-bit port. Captured in `notebooks/00_environment.ipynb` and
  `results/smoke_mlx.json`.
- One-sentence EN-to-NL smoke output: produced non-empty Dutch for a
  patient-leaflet dosing sentence. The owner does not read Dutch and does not
  judge quality by eye; Tasks 4-5 build the metrics for that.
- Peak memory (one short generation, `max_tokens=128`): **2.48 GB**, well
  under the 8 GB hypothesis and the 24 GB machine ceiling.
- Known cosmetic artefact: the generation continues past the first
  `<end_of_turn>` because the smoke harness does not wire the tokenizer's EOS
  into the stop condition. Task 7's `MlxTranslator` will stop on EOS.

### 2026-12-10 - Owner update to standards, mid-task

Mid-Task-0, the owner tightened `docs/engineering-standards.md`, the plan's
Global Constraints and `docs/notebook-standards.md`:

- No docstrings anywhere.
- No comments except a single-line `# why:` for a non-obvious constraint.
- No emojis or decorative symbols in code or notebook code cells.
- New `scripts/check_code_style.py` enforces the above; test-first in
  `tests/test_code_style.py`.

Applied to every file written in this task; the approach note above was also
rewritten in-place. The style checker runs over `src/`, `scripts/`, `tests/`
and notebook code cells (not markdown prose, per the plan's wording), and
sits in the pre-commit chain between type check and pytest.

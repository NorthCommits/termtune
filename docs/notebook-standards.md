# Notebook standards (the lab record)

Every stage of TermTune is documented in a Jupyter notebook under `notebooks/`.
The notebook is the project's lab record and its main portfolio artifact: a pharma
or localisation reader should understand what was done, what was seen, and what it
means by reading it top to bottom without running anything. Work as a senior data
scientist would: hypotheses stated, evidence shown, uncertainty quantified,
limitations admitted.

## 1. Division of labour

- Logic lives in `src/termtune/`, follows `docs/engineering-standards.md`, and is unit-tested. Notebooks import it. A notebook
  never contains a function that a later notebook needs (move it to `src/`).
- Notebooks orchestrate, display, and interpret. Heavy jobs (full inference runs,
  LoRA training, metric scoring of thousands of segments) run through `scripts/`
  and write to `results/`. The notebook then loads those files and shows them, and
  includes the exact command used to produce them in a code cell that is shown but
  not executed (or a markdown code block).
- Small and fast steps (a few seconds) run inside the notebook.

## 2. Required structure of every notebook

1. **Title cell (markdown):** notebook name, plan task number, date, status
   (draft / final), inputs (files it reads), outputs (files it writes).
2. **Environment cell (code, tagged `setup`):** calls `termtune.nbutils.env_banner()`
   which prints Python and package versions, git commit hash, machine, and seed.
3. **Question and why it matters (markdown):** what we want to learn, the
   hypothesis or expectation written BEFORE looking at results, and what result
   would change our decision.
4. **Method (markdown):** what we will do and why this approach over alternatives,
   in plain language.
5. **Analysis sections**, each following the same rhythm:
   - markdown: what this step does and why;
   - code: short cell(s);
   - visible output: table, figure, or printed result, never hidden or cleared;
   - markdown **"What we see"**: the observation, with numbers and sample sizes;
   - markdown **"What it means"**: interpretation, decision, or follow-up.
6. **Cases section:** concrete examples. At least 10 randomly sampled (seeded, not
   cherry-picked) examples, plus deliberately chosen edge cases and failure cases,
   each labelled as sampled or chosen, and annotated with automatic check results
   (the owner does not read Dutch, so never judge Dutch fluency by eye).
7. **Limitations and caveats (markdown).**
8. **Conclusions and decisions (markdown):** bullets, each tied to evidence above,
   with a pointer to the matching entry in `docs/decisions.md`.
9. **Hand-off (markdown):** which files the next notebook consumes and anything it
   must know.

## 3. Output and interpretation rules

- Every number has context: compared with what, on how many segments, with what
  uncertainty (bootstrap CI where applicable).
- Separate observation ("term success rose from 61.2% to 78.9%") from inference
  ("the model learned the unseen terms") and say what would falsify the inference.
- Report surprises, nulls, regressions, and failed attempts. Keep them in the
  notebook; do not delete cells that disagreed with the hypothesis, annotate them.
- Tables: pandas with sensible rounding and a caption line. Figures: title, axis
  labels with units, legend, n in the title or caption, readable at README size.
- Prose is concise and plain. No filler, no unexplained jargon, no claims the
  evidence above does not support.
- Show data-quality checks explicitly where relevant: counts before and after each
  filter, duplicate and overlap rates, leakage checks and their results.

## 4. Reproducibility and hygiene

- Seeds fixed (`config.SEED`) and printed. No hidden state: "Restart kernel and run
  all" must succeed and reproduce the stored outputs (apart from timings).
- Explanations belong in markdown cells, not in code comments or docstrings; code cells follow the no-docstring, `# why:`-only comment and no-emoji rules.
- Cells small and single-purpose. No commented-out dead code. No absolute paths;
  use `termtune.config`.
- Never touch test sets before Task 9. Notebooks 01 to 08 may only read train/dev
  (and the stress set built from EPAR-fresh references, which is not model output).
- Never print or store API keys or `HF_TOKEN`; never display `.env`, environment dumps, or request headers. Large outputs are truncated; images kept small.
- Execution counts are sequential and no cell has a stored error output.

## 5. Version control

- Commit notebooks WITH outputs: the stored outputs are the record.
- Pair each notebook with a `jupytext` percent-format `.py` file so diffs are
  reviewable. The `.ipynb` is authoritative for outputs.
- `scripts/lint_notebooks.py` enforces section 2 and 4 mechanically (see below) and
  must pass before every commit. `scripts/run_notebooks.sh` re-executes all
  notebooks headlessly (nbconvert/papermill) and fails on any error.

## 6. What the lint checks
- First cell is markdown with the title fields; last two cells are markdown headed
  "Conclusions and decisions" and "Hand-off".
- Headings present: Question, Method, Cases, Limitations.
- Every non-`setup` code cell is followed by a markdown cell containing "What we
  see"; the section ends with "What it means". Cells tagged `command-only` are
  exempt.
- No cell has an error output; execution counts are sequential; no empty outputs
  for code cells not tagged `silent`.
- No file over 2MB; no string matching an API-key pattern.

## 7. Notebook per plan task

| Notebook | Plan task | Core content |
|---|---|---|
| `00_environment.ipynb` | 0 | versions, MLX smoke test, memory headroom |
| `01_data_preparation.ipynb` | 1 | cleaning funnel, duplication, leakage naive vs clean |
| `02_epar_fresh.ipynb` | 2 | collection, alignment quality, provenance, overlap check |
| `03_glossary.ipynb` | 3 | mining, precision audit, held-out terms, coverage |
| `04_eval_terms_and_critical.ipynb` | 4 | metric behaviour on hand-made cases, edge cases |
| `05_eval_quality_and_validation.ipynb` | 5 | quality metrics, stress-set detection rates, blind spots |
| `06_llm_judge.ipynb` | 6 | judge design, caching, validation on stress set |
| `07_bakeoff.ipynb` | 7 | candidates compared, failures, base-model decision |
| `08_training.ipynb` | 8 | data mix, curves, sweep, selection on dev |
| `09_final_evaluation.ipynb` | 9 | base vs tuned, CIs, breakdowns, error analysis |
| `10_results_story.ipynb` | 10 | the polished narrative; what the evidence supports |

## 8. Senior-reviewer checklist (applied before declaring a notebook final)
- Could a stranger reproduce it, and would they get the same numbers?
- Was the hypothesis written before the result?
- Is there a baseline, and is the comparison fair (same data, prompts, decoding)?
- Is leakage addressed and shown?
- Are uncertainty and sample sizes visible?
- Are failures analysed, not just averages?
- Does each conclusion follow from displayed evidence, and are limits stated?

# Record keeping: log everything for the final report

Purpose: when TermTune is finished we must be able to write a complete, honest
report from the repository alone. Every finding, analysis, result, issue and
outcome is recorded as it happens, with evidence pointers. Memory of the work is
not a source.

## 1. What is recorded and where

| Record | Location | Rule |
|---|---|---|
| Per-task log | `docs/project-log/NN-<name>.md` | One file per task, from `_template.md`. Written while working, finished before the task's last commit. |
| Index | `docs/project-log/INDEX.md` | One line per task: date, status, commit hash, link, headline outcome. |
| Issue register | `docs/project-log/issues.md` | Every problem, bug, surprise, blocker or data-quality finding gets an ID (`I-001`...), with cause, resolution and status. Append-only. |
| Report notes | `docs/project-log/report-notes.md` | Running list of material worth putting in the final report: tables, figures, claims with evidence pointers, negative results, quotes of numbers. |
| Decisions | `docs/decisions.md` | Unchanged: choices with reasons and alternatives. Logs link to it. |
| Run registry | `results/registry.jsonl` | One row per experiment or evaluation run: run id, task, date, git hash, config, output files, headline metrics. Written by `termtune.registry.log_run`. |
| Notebooks | `notebooks/` | The narrative evidence, per `docs/notebook-standards.md`. Logs point to notebook sections. |
| Lead reviews | in the task log, section "Lead review" | The owner pastes the lead's review after each task; the builder records it verbatim and how each point was addressed. |

## 2. Rules

- Write as you go. Do not reconstruct at the end. A finding is logged when it is
  seen, an issue when it appears, a result when it is produced.
- Every number in a log has: what it measures, sample size, where it came from
  (file or notebook cell), and the git hash of the code that produced it.
- Record failures, dead ends, negative and null results, and abandoned ideas with
  the reason. These are report material, not noise.
- Record resource facts: runtime, peak memory, disk used, API calls made, models
  and versions, dataset versions and sizes.
- Do not edit earlier entries to change history. Corrections are new dated entries
  that reference the old one.
- Never record secrets. Never paste Dutch text and then judge its quality by eye;
  record automatic check results next to any example.
- Plain text, no emojis. Markdown tables for results.
- The task log may link to notebooks and results files rather than copy large
  tables, but headline numbers are always written into the log itself.

## 3. Closing step for every task (gate)

A task is not complete, and the next prompt must not start, until:
1. the task log exists, is filled from the template, and is committed;
2. `INDEX.md`, `issues.md`, `report-notes.md` and `results/registry.jsonl` are
   updated for this task;
3. every run that produced a number is in the registry with its git hash;
4. the final reply to the owner states the log path and lists new issue IDs.

Each next task begins by reading the previous task's log, `issues.md` (open items)
and `report-notes.md`.

## 4. Final report

At the end, a report-writing task compiles `docs/REPORT.md` only from these
records: problem and motivation, data and leakage control, glossary, evaluation
design and its validation, bake-off, training, results with confidence intervals,
failures and limitations, issue history, and what the evidence does and does not
support. Any claim without a log or registry pointer is cut.

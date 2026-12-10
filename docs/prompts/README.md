# Prompts for Claude Code

Roles: Claude (chat) is the lead and reviews at the gates. Claude Code builds, one
task at a time, from `docs/superpowers/plans/2026-12-10-termtune.md`.

Run Claude Code from the repo root (`~/Developer/termtune`). Paste ONE prompt at a
time. Do not start the next task until you have reviewed the previous one (the
three hard gates are marked below).

## Prompt 0: first task (paste this to start)

```
You are the builder on TermTune. Before doing anything, read in full:
docs/design.md, docs/eval-protocol.md, docs/notebook-standards.md,
docs/engineering-standards.md, docs/record-keeping.md, and
docs/superpowers/plans/2026-12-10-termtune.md.

Use the superpowers:executing-plans skill. Implement ONLY Task 0 of the plan.

Rules:
- Follow the plan's Global Constraints exactly. Deterministic code is test-first.
- Code style: NO docstrings, NO comments (only a one-line `# why:` for a
  non-obvious constraint), NO emojis anywhere. Explain through names, types and
  small functions; put reasons in the notebook and docs/decisions.md.
- Think before coding: write the approach note in docs/decisions.md first, then
  tests, then code, as docs/engineering-standards.md requires. Write clean,
  well-structured, typed code. Before using any library API, verify it with the
  Context7 MCP server if available (tell me if it is not), otherwise the official
  docs; record versions. Use the skills named in the standards (TDD, systematic
  debugging, verification-before-completion, code review) and pass all quality
  gates before each commit.
- Deliver the task's notebook to docs/notebook-standards.md: hypothesis before
  results, real visible outputs, "What we see" and "What it means" after each
  result, sampled and edge cases, limitations, conclusions. Run
  scripts/lint_notebooks.py once it exists, and execute the notebook top to bottom.
- Logic goes in src/termtune and is tested; the notebook narrates and shows.
- I cannot read Dutch. Never judge Dutch quality by eye; use the checks in the
  protocol, and say plainly when evidence is not enough to claim something.
- Record every significant choice in docs/decisions.md (date, choice, reason,
  alternatives considered).
- Keep complete records per docs/record-keeping.md: log every finding, analysis,
  result, issue and outcome as it happens in docs/project-log/, with sources and
  git hashes, including failures and negative results. The task is not complete
  until its log, INDEX.md, issues.md, report-notes.md and results/registry.jsonl
  are updated and committed.
- Do not use any data source or tool that needs a licence we do not have.
- Secrets (HF_TOKEN, GROQ_API_KEY) are in the gitignored .env. Never read it aloud,
  print it, or paste it anywhere; load it only through config.py.
- If something in the plan is ambiguous, wrong, or impossible on this machine,
  stop and tell me what you found and what you propose. Do not silently lower the
  rigour of the evaluation or skip a step.

When done, reply with: what was delivered (files), test and lint results, the
notebook's key findings in 5 lines, any decisions you made, and anything I should
check before Task 1. Commit when everything passes.
```

## Prompt template for every later task

Replace N and the notebook name (see the table in docs/notebook-standards.md).

```
Continue as the TermTune builder. Re-read docs/design.md, docs/eval-protocol.md,
docs/notebook-standards.md, docs/engineering-standards.md, docs/record-keeping.md,
docs/decisions.md, the previous task's log in docs/project-log/, docs/project-log/issues.md
(open items), docs/project-log/report-notes.md, and Task N of
docs/superpowers/plans/2026-12-10-termtune.md. Implement ONLY Task N, test-first,
and deliver notebooks/NN_<name>.ipynb to the notebook standards. Same rules as
before (approach note first, verify library APIs with Context7, quality gates): record decisions, never lower evaluation rigour silently, stop and report
if blocked. Before finishing, complete the task log and registry (docs/record-keeping.md section 3).
Finish with: the log path, new issue IDs, files delivered, test and lint results, 5-line summary of
the notebook's findings, decisions made, and what I should check before Task N+1.
Commit when green.
```

## Hard gates (stop and send the result to the lead before continuing)

- After Task 2: EMA reuse terms and the EPAR-fresh alignment quality.
- After Task 7: bake-off report. The lead confirms the base model before training.
- After Task 9: final results. The lead reviews what the evidence supports before
  any README claim is written.

## Rules for the lead when reviewing a task

0. After each review, paste the lead's feedback into the next Claude Code prompt
   as "Lead review of Task N:" so the builder records it verbatim in the task log
   and logs how each point was addressed.

1. Open the notebook first. Does it read as a story, with interpretation after
   every output? Are hypotheses written before results?
2. Check the decisions entries and anything marked "stopped and asked".
3. Check leakage and denominator handling (failed generations counted).
4. Only then approve the next prompt.

# TermTune: design

Status: APPROVED by owner 2026-12-10, with the evaluation protocol (5.5) amended to be medical-specific. Nothing below is built yet.
Owner: Swapnil. Lead/manager: Claude (chat). Builder: Claude Code.

## 1. Intent and why

Pharma and regulatory translation today is a human-in-the-loop process: a linguist
supplies ground-truth translations and approved glossaries, software is built around
that (glossary enforcement, translation memory), and machine output is validated
against the linguist's work. The expensive part is terminology: one wrong term in a
product leaflet is an error a reviewer has to catch.

TermTune asks: can a small, local, LoRA-tuned open model learn pharmaceutical
terminology well enough that a measured, reproducible gain in terminology adherence
shows up over its own base model, running on a laptop? The deliverable is a portfolio
project that a pharma/localisation team would find credible, so the evidence matters
more than the demo.

Headline claim we want to be able to make honestly:
"Fine-tuned 4B model, runs on a MacBook, reaches X% terminology success on unseen
EMA documents vs Y% for the base model, with no quality loss on general text."

## 2. Goals, non-goals, anti-goals

Goals
- Pick the base model by a measured bake-off, not by assumption.
- Train with LoRA on Apple Silicon (MLX), reproducibly, from one command per stage.
- Show improvement in terminology adherence in two modes:
  (a) internalised: no glossary in the prompt, the model has learned the terms;
  (b) glossary-following: glossary in the prompt, the model obeys it.
- Show it with a baseline, an ideal reference (the linguist translation), and
  statistical confidence, on data the model did not train on.

Non-goals
- Replacing linguists or claiming regulatory-grade output.
- Many languages. One pair only: English -> Dutch (nl). Spanish is a stretch goal.
- Training from scratch, full fine-tuning, or any paid compute.

Anti-goals (a technically working project that still fails)
- Test data leaking into training (EMEA is extremely repetitive; see 5.1).
- A gain that exists only on text the base model memorised.
- Cherry-picked examples instead of aggregate numbers with confidence intervals.
- Quality regression on general Dutch hidden behind a terminology win.

## 3. Constraints

- Hardware: MacBook M4 Pro, 24GB unified memory. Keep sequence length and batch
  size small; 4B-class models with 4-bit base (QLoRA-style) are the target. A 24GB
  Mac has been reported to swap heavily on even a 2B model with careless settings.
- LLM access: free Groq key only. Use it for reference/judge calls, never as a
  dependency of the core pipeline. Respect rate limits; cache every response.
- No paid APIs, no cloud GPUs.
- Licensing: UMLS/SNOMED/MedDRA need licences, so we do not use them. Gemma models
  are under the Gemma licence. The EMEA corpus licence is listed as unknown on its
  Hugging Face card; treat it as research use, cite OPUS (Tiedemann 2012), and
  check EMA's reuse terms before publishing any scraped documents.

## 4. Approaches considered

A. Fine-tune TranslateGemma-4B (already a translation specialist).
   Strong baseline, so any gain is credible but small.
B. Fine-tune a general small model (Gemma 3 4B / Qwen).
   Big before/after, but a reviewer asks why not start from a translation model.
C. Bake-off first, then fine-tune the winner with glossary-in-prompt training.
   Follows the owner's 5 steps, gives the project its narrative, and puts the
   effort on terminology, which is the thing that matters commercially.

Chosen by owner: C. Language pair: en -> nl (my pick: Spanish is so well covered
there is less headroom). Focus metric: terminology adherence.

## 5. Pipeline

### 5.1 Data
- Source: EMEA (OPUS), en-nl: official EMA product-information translations.
- EMEA repeats the same standard statements across thousands of products. A random
  sentence split would leak. Required: normalise and de-duplicate by source
  sentence; split so no source sentence (or near-duplicate) in test appears in
  train; prefer a document-level split using OPUS document files.
- Clean PDF-to-text noise (broken lines, headers, hyphenation, length outliers).
- Three evaluation sets:
  1. EMEA-test: held-out, de-duplicated, in-distribution.
  2. EPAR-fresh: recent English/Dutch EMA documents published after the base models'
     training cutoffs (the leakage-proof test). Collect via EMA's public site;
     builder to confirm reuse terms first.
  3. General: a small general-domain en-nl set (e.g. FLORES/WMT-style) to detect
     forgetting.

### 5.2 Glossary
- Mine en->nl term pairs from the training split (term extraction + alignment),
  and add official standard terms from EMA's QRD reference documents.
- Hold out a set of terms never seen in training, to test generalisation vs copying.
- Output: versioned glossary files with provenance for every entry.

### 5.3 Bake-off (owner step 1)
- Candidates: TranslateGemma-4B-it (MLX 4-bit builds exist in mlx-community), a
  Gemma 3 4B instruct, a Qwen instruct at 4B-8B, an NLLB model as the classic-NMT
  reference, and a large Llama via Groq as a ceiling (reference only).
- Same prompts, same sets, same metrics. Pick by terminology success first, then
  quality, then speed/memory. Record everything, including losers.

### 5.4 Fine-tuning (owner step 3)
- LoRA/QLoRA via mlx-lm on the chosen base. Start at a few thousand examples,
  scale up only if the curve says so.
- Training mix: three prompt conditions (no glossary, correct glossary, glossary
  with a distractor entry) so the model learns both internalising and obeying.
- Small, logged sweep (rank, LR, data size). Keep a general-translation slice in
  the mix to limit forgetting. Early stopping on a dev set, never on test.

### 5.5 Evaluation (owner steps 4-5)
The full specification is in `docs/eval-protocol.md`. It is written and frozen
(committed, hash recorded) BEFORE any model is scored, so metrics cannot be picked
after seeing results. Summary: tiered evaluation, headline = terminology success
rate; critical-error checks (numbers/units/dosage, negation, drug names);
reference-based quality (chrF++, COMET, MetricX/xCOMET, a non-fine-tuned
cross-check); a Groq LLM judge as supporting evidence only; and a synthetic
error-injection test that validates every metric on our domain, because the owner
cannot read Dutch and no human Dutch annotation exists for this domain.

### 5.6 Portfolio packaging
- README leading with the results table, method, and honest limitations.
- Adapter + model card (respecting the Gemma licence), reproducible scripts.
- Small side-by-side demo (base vs tuned, terms highlighted). Format is a builder
  call; it must run on the Mac.

### 5.7 Notebooks as the lab record
Each stage is documented in a notebook under `notebooks/` following
`docs/notebook-standards.md`: question and hypothesis first, method, real outputs,
"What we see" and "What it means" after every result, sampled and edge cases,
limitations, conclusions linked to `docs/decisions.md`. Logic lives in tested
`src/` code; heavy jobs run via scripts and the notebook loads and interprets the
results. A lint script enforces the structure.

### 5.8 Phase 2 (optional, after the LoRA results): preference and RL stage
Only started after Task 9 and an explicit owner go-ahead. Question: does a
preference or RL stage on top of the SFT model add terminology adherence beyond
SFT alone? Research and a staged plan are in `docs/rl-research.md`. Compared as an
ablation under the same frozen evaluation protocol.

### 5.9 Record keeping and final report
Every finding, analysis, result, issue and outcome is logged as it happens under `docs/project-log/` and `results/registry.jsonl`, per `docs/record-keeping.md`. The final report (`docs/REPORT.md`) is compiled only from these records.

## 6. Success criteria

- Tuned model beats its base on unseen-term and unseen-document terminology
  success, with confidence intervals excluding zero, on EPAR-fresh.
- chrF++ does not drop meaningfully on the general set.
- Everything reruns from the repo with documented commands.
A null or small result is still reported as is.

## 7. Left to the builder
Library and tool choices, directory layout, config format, exact hyperparameters,
term-extraction method, demo framework, test strategy for the pipeline code.
Builder should record any significant choice in docs/decisions.md with a reason.

## 8. Open items for the owner
- Resolved: owner does not read Dutch, so evaluation cannot rely on the owner's
  judgement. Metric validation (synthetic error injection) and an optional
  native-speaker audit sheet cover this. Dutch confirmed (Spanish stretch).

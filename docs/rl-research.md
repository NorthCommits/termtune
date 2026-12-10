# Phase 2 research: would reinforcement learning beat LoRA SFT here?

Status: research only. Nothing in this file is built. Start only after Task 9 and
an explicit owner go-ahead. Researched 2026-12-10.

## Question
After supervised LoRA fine-tuning (SFT) teaches terminology, does a preference
optimisation or reinforcement learning (RL) stage improve terminology adherence
further, without hurting overall quality or critical-error rates?

## What the evidence says

1. Closest precedent: preference optimisation on post-edits for terminology
   (Berger et al., 2025, English-German, Tower 7B, 123k examples). Best setting
   combined SFT and preference objectives and reached 56.3% term accuracy against
   53.7% for the SFT baseline, a statistically significant gain of about 2.6
   points, with COMET statistically unchanged. Term-only losses raised term
   accuracy but reduced COMET and chrF, so full-sequence SFT had to stay in the
   mix. Limits: one language pair, modest absolute gain, and the authors name RL
   with verifiable rewards as untested future work.
   Expectation for us: a small, real gain at best. Plan for that, not a leap.

2. GRPO for terminology adherence exists (WMT25 paper from Barcelona
   Supercomputing Center): trains with monolingual data only, reward jointly
   optimises terminology adherence and translation quality, reports significant
   gains across language pairs and architectures.
   GRPO with quality-estimation rewards also helps small models in other settings
   (idiom translation with 3B and 8B models; seq2seq NLLB 600M and 1.3B).

3. Contrastive Preference Optimisation (CPO) is a variant of DPO built for machine
   translation, available in the MLX training library. A direct CPO vs SFT study on
   two language pairs exists for domain adaptation with translation memories, and a
   broader empirical analysis asks whether preference alignment is always the best
   option for LLM translation; both argue the answer depends on data quality and
   which metric is optimised. Read both before designing the experiment.

4. Main risk: reward hacking. Training against QE-style metrics can amplify
   holes in the metric; one 2026 study reports models collapsing into repeating the
   source sentence, and proposes word-alignment and language-alignment terms in
   the reward. A separate Google study shows neural metrics overestimate quality
   of outputs optimised against them, so the optimised metric cannot also be the
   judge of success.

5. Tooling: `mlx-lm-lora` supports SFT, DPO, CPO, ORPO and GRPO with Gemma-family
   models on Apple Silicon, with a documented GRPO group-size argument. It is a
   community project, so versions move fast: verify the API with Context7 and pin
   the version. Whether GRPO with a group of sampled completions fits in 24GB for a
   4B 4-bit model with LoRA is NOT established by anything I found; it needs a
   measured spike.

## Design implications for TermTune

- Goodhart control. If the reward is term success rate, the headline Tier 1 metric
  is no longer an independent measure. Mitigations:
  - the reward uses TRAIN glossary terms only; the headline stays on EPAR-fresh and
    on held-out terms the policy never saw in reward or training;
  - success is also judged by independent measures: Tier 2 critical errors, chrF++,
    COMET, the validated Groq judge, and the optional native-speaker audit;
  - the reward set and the stress set stay separate.
- Anti-hacking guards in the reward: penalise source copying (similarity to source
  above a threshold), wrong-language output (language ID), length outliers, and
  any Tier 2 critical error (numbers, negation, names). Keep a quality term so
  fluency is not traded away.
- Keep the SFT loss in the mix or start from the SFT adapter, as the evidence says
  term-only objectives hurt overall quality.

## Staged plan (each stage is an ablation row in the final report)

Stage 2a, CPO/DPO preference pairs (offline, cheap, closest to the SFT pipeline).
- Build pairs automatically: chosen = linguist reference; rejected = a model
  output (SFT or base) that fails one or more glossary terms or a critical check,
  from train data only. Pairs where both sides satisfy all terms are dropped.
- Train a LoRA preference stage on top of the SFT adapter with CPO (and DPO as a
  comparison), small beta sweep.
- Compare: SFT only vs SFT+CPO vs SFT+DPO, same frozen eval.

Stage 2b, GRPO with a verifiable terminology reward (only if 2a shows promise).
- Reward = weighted sum: term success on train terms, quality guard (chrF++ against
  reference or a QE score), minus penalties for the hacking guards above.
- First run is a feasibility spike: group size 4, short sequences, measure peak
  memory and time per step. Abort rules for memory as in Task 8.
- Compare: SFT vs best of 2a vs GRPO, same frozen eval.

Success bar (declared before running): improvement on EPAR-fresh unseen-term
success with a paired bootstrap 95% CI excluding zero, no rise in Tier 2 critical
error rates, and no drop in chrF++ or judge scores beyond the CI. A null result is
reported as a null.

## Open questions to settle before building
- Is a measured 2 to 3 point gain worth the added complexity for the portfolio, or
  is the cleaner story "SFT with glossary-in-prompt, evaluated rigorously"? The
  ablation table is valuable either way.
- Which independent quality guard to use in the reward given the owner cannot read
  Dutch and COMET is less reliable on biomedical text.

## Sources
- Berger et al., Learning to Translate Ambiguous Terminology by Preference
  Optimization on Post-Edits, arXiv 2507.03580
- Garcia Gilabert et al., GRPO for terminology-aware translation, WMT 2025
- Garcia-Estrada et al., Reference-Free RL Fine-Tuning for MT: A Seq2Seq
  Perspective, arXiv 2605.15976
- MTQE rewards for idioms with GRPO, arXiv 2601.06307
- Gisserot-Boukhlef et al., Is Preference Alignment Always the Best Option to
  Enhance LLM-Based Translation?, arXiv 2409.20059
- Vieira and Castaldo, Data-Efficient Domain Adaptation for LLM-based MT using
  Contrastive Preference Optimization, arXiv 2510.27556
- Liu et al., Mending the Holes: Mitigating Reward Hacking in RL for Multilingual
  Translation, arXiv 2603.13045
- Kovacs, Deutsch, Freitag, Mitigating Metric Bias in MBR Decoding, WMT 2024
- mlx-lm-lora project (PyPI and GitHub)

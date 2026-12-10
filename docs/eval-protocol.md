# TermTune evaluation protocol

Status: SPEC. Must be committed and its git hash recorded in every results file
before any base or tuned model is scored. Changes after that need a dated,
reasoned amendment at the bottom, and results run before it are re-reported.

## Why this protocol looks the way it does (evidence)

- Metrics fine-tuned on human judgements generalise worse to biomedical text. On
  the Bio MQM data (21 systems, ~25k annotated segments), COMET-MQM fell from
  0.328 (WMT news) to 0.249 (bio) segment-level Kendall tau and BLEURT from 0.214
  to 0.100, while non-fine-tuned metrics such as PRISM and BERTScore did not show
  the gap. COMET-DA was still the best in absolute terms (0.284). Bio MQM does NOT
  cover English-Dutch. => never trust one neural metric; cross-check, and validate.
- String overlap hides clinically serious errors: a dosage error can score the same
  as a harmless one-token difference (PharmMT). => deterministic critical-error
  checks are first-class metrics, not extras.
- Terminology and omission errors are the ones most associated with high clinical
  risk in healthcare MT error taxonomies. => terminology is the headline, omission
  is tracked.
- WMT25 terminology task design: overall quality + terminology success rate +
  terminology consistency; with no / proper / random glossary conditions.
- LLM judges and span metrics (xCOMET) can match experts on benchmarks but are not
  guaranteed on a new domain/language. => validate them before relying on them.

## Test sets
EMEA-test (held out, deduplicated), EPAR-fresh (post-cutoff EMA documents, the
headline set), General (forgetting check). Each segment keeps: source, reference,
document id, and the list of glossary terms occurring in it (flagged seen/unseen).

## Conditions
Models: each bake-off candidate; final: base vs tuned.
Glossary in prompt: none / proper (terms present in the segment, correct) / random
(same count of irrelevant terms). Decoding: greedy, fixed seed, same max length.

## Tier 1: terminology (HEADLINE)
- Term success rate: fraction of source glossary terms in a segment whose approved
  Dutch rendering appears in the output. Dutch is inflected and compounds heavily:
  match on lemmas (spaCy/Stanza Dutch pipeline) with a conservative fuzzy fallback;
  report strict-match and lenient-match both. Unit tests with hand-written cases
  (inflection, compound, plural, capitalisation).
- Split results: seen terms vs unseen (held-out) terms; frequent vs rare terms;
  term category (anatomy, adverse reaction, dosage form, route, procedure text).
- Term consistency: same source term -> same rendering within a document.
- Headline claim uses EPAR-fresh, unseen-document, both "no glossary"
  (internalised) and "proper glossary" (obeying).

## Tier 2: critical-error checks (deterministic, reported as error rates)
- Numbers/units/dosage: extract numerals, ranges, percentages, dates, units
  (mg, ml, mcg, IU, %, etc.) from source; require them in the output after
  normalising Dutch conventions (decimal comma, thousands separator, date order).
  Report missing, added, and altered values separately.
- Negation/contraindication: heuristic check on a curated EN/NL negation cue list
  (not, no, never, do not, must not / niet, geen, nooit, mag niet). Flag mismatches
  for review; report as a heuristic, not ground truth.
- Drug and product names (INN, brand names, capitalised tokens): should normally
  survive untranslated; flag alterations.
- Omission / addition: length-ratio outliers plus unaligned content; untranslated
  copy of the source (language-ID check).
- Any critical-error rate must not rise in the tuned model.

## Tier 3: reference-based quality (supporting)
- chrF++ and BLEU (BLEU reported only for comparability).
- COMET-DA (best bio correlation in the study above) and MetricX (hybrid) and/or
  xCOMET for error spans, subject to fitting in 24GB; run sequentially, cache scores.
- One non-fine-tuned cross-check (BERTScore or Prism).
- Interpretation rule: a quality win is claimed only if at least two metric
  families agree in direction. Disagreement is reported, not hidden.
- Reference quality: EMEA references come from PDF extraction and alignment.
  Flag low-confidence pairs (alignment noise, extreme length ratio) and report
  results with and without them.

## Tier 4: LLM judge (supporting only, Groq free tier)
- MQM-style error annotation by a strong Groq-hosted model, reference-aware,
  blind to which system produced the output, randomised order, fixed rubric that
  weights terminology, accuracy and omission above style.
- Judge validation is mandatory (see Metric validation). If the judge cannot catch
  injected errors at an acceptable rate, it is dropped from claims.
- Cache every call; respect rate limits; two different judge models if available
  and report their agreement.

## Metric validation (replaces the owner's inability to read Dutch)
Build a stress set from EPAR-fresh references by programmatically corrupting them
(in the spirit of SMAUG): flip negation, change a number or unit, swap a
glossary term for a wrong one, delete a clause, insert a hallucinated clause,
alter a drug name. For every metric and the judge, report detection rate: how often
the corrupted version scores worse than the clean reference, by error type.
This tells us which metrics are blind to which errors in OUR domain and language.
Metrics that miss an error type cannot be used to claim that type is fixed.

## Human audit (optional, recommended)
Generate a blind CSV of ~100 stratified segments (source, reference, base output,
tuned output, order randomised) for a native Dutch speaker to mark preference and
critical errors. Not required to publish; if done, it outranks every automatic
metric. Check whether the CD-ESA dataset (human error-span annotations including
EMEA) has usable overlap for en-nl; if so, use it to sanity-check metrics.

## Statistics
Paired bootstrap resampling (>=1000 resamples) over segments, grouped by document,
for every difference; report mean difference with 95% CI. Multiple comparisons:
the headline metric is declared in advance (Tier 1, EPAR-fresh, unseen terms).
All others are exploratory and labelled so.

## Reporting
One script builds the results report from saved outputs: tables per tier,
CI-annotated deltas, per-category breakdowns, 20 randomly sampled (seeded, not
chosen) side-by-side examples, and the metric-validation table. Failures and nulls
are included.

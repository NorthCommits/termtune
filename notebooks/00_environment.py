# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.8
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # 00 Environment
#
# - Notebook: `00_environment.ipynb`
# - Plan task: Task 0 - scaffold, environment, MLX smoke test
# - Date: 2026-12-10
# - Status: draft
# - Inputs: `results/smoke_mlx.json` (produced by `scripts/smoke_mlx.py`), repo-root `.env`.
# - Outputs: this notebook (committed with its stored outputs). No files written.
#

# %% tags=["setup"]
from termtune.nbutils import env_banner

env_banner()

# %% [markdown]
# ## Question and why it matters
#
# Can this MacBook (M4 Pro, 24 GB) load the base translation model we plan to
# fine-tune, produce an EN-to-NL translation with its own chat template, and
# stay comfortably under the memory ceiling? Nothing downstream is credible if
# the environment itself is unstable.
#
# Hypothesis, written before the run: `mlx-community/translategemma-4b-it-4bit`
# loads via `mlx_lm.load`, produces a plausible Dutch sentence, and peaks under
# 8 GB of unified memory (enough headroom for later LoRA training at batch
# size 1-2, seq len 512, per `docs/design.md` section 3). A result above 12 GB
# would force a smaller base candidate; between 8 and 12 GB would be a yellow
# flag to revisit in Task 7.
#

# %% [markdown]
# ## Method
#
# `scripts/smoke_mlx.py` was executed from the repo venv with the HF token
# loaded via `termtune.config.require_env`. The script calls
# `huggingface_hub.whoami` (prints only the account name), `mlx_lm.load` with
# the 4-bit model, renders the model's own chat template on a one-sentence
# patient-leaflet example, calls `mlx_lm.generate` with `max_tokens=128`, and
# records peak GPU memory via `mx.get_peak_memory()`. The resulting JSON is
# loaded and inspected below. We deliberately do NOT judge the Dutch output
# by eye: the author cannot read Dutch, and quality metrics come later in
# Tasks 4 and 5.
#
# Command used (not re-executed here; the heavy part has already run):
#
# ```
# uv run python scripts/smoke_mlx.py
# ```
#

# %% [markdown]
# ## Environment and smoke result
#
# Load the record produced by the smoke script.

# %%
import json
from pathlib import Path

record = json.loads((Path("..") / "results" / "smoke_mlx.json").read_text())
print("model_id       :", record["model_id"])
print("src sentence   :", record["src"])
print("output (Dutch) :", record["output"].split("<end_of_turn>")[0].strip())
print("peak memory GB :", round(record["peak_memory_gb"], 3))
print("max_tokens     :", record["max_tokens"])

# %% [markdown]
# What we see. The 4-bit TranslateGemma loaded, used its own chat template
# (source and target language embedded as `(en)` and `(nl)` in the
# system-style instruction), and produced a non-empty Dutch string for a
# one-sentence dosing instruction. Peak memory was well under the 8 GB
# hypothesis threshold (full value printed above; n = 1 generation). The raw
# string continues with repeated `<end_of_turn>` tokens because the
# tokenizer's EOS is not yet wired into the generation stop condition - this
# is a known artefact of our smoke harness, not the model.
#

# %% [markdown]
# ### Prompt template rendered for this model
#
# Shown so Task 7 can reuse it verbatim.

# %%
print(record["prompt"])

# %% [markdown]
# What we see. The template is a plain-text instruction naming source
# language `(en)` and target language `(nl)` inside a `<start_of_turn>user`
# ... `<end_of_turn>` wrapper, followed by `<start_of_turn>model`. No
# structured `source_lang_code` / `target_lang_code` fields were needed - the
# structured form failed and the plain-text fallback rendered the same
# template the model card documents.
#

# %% [markdown]
# ### Memory headroom check

# %%
peak = record["peak_memory_gb"]
mac_gb = 24
print(f"peak used       : {peak:.2f} GB")
print(f"machine total   : {mac_gb:.0f} GB")
print(f"headroom        : {mac_gb - peak:.1f} GB")
print(f"under 8 GB hyp  : {peak < 8.0}")
print(f"under 12 GB cap : {peak < 12.0}")

# %% [markdown]
# What we see. Peak memory is comfortably below 8 GB. More than 20 GB is
# free, which is the budget LoRA training will need (gradient activations,
# optimiser state in fp16).
#
# What it means. The base-of-base candidate for Task 7 fits with margin. The
# 2 GB operating-system / IDE background usage already on the machine still
# leaves enough for the planned batch-size-1-to-2, seq-len-512 LoRA run. If
# training exceeds this, we abort per Task 8's memory guard rather than
# swap.
#

# %% [markdown]
# ## Cases
#
# This notebook runs a single translation; it is a hardware / toolchain
# probe, not an evaluation. One sampled case (the dosage sentence above) plus
# the deliberately chosen edge case of inspecting the raw prompt template.
# No Dutch quality claim is made - see `docs/eval-protocol.md` for how
# terminology, critical-error and reference-based metrics will be built in
# Tasks 4 to 6.
#

# %% [markdown]
# ## Limitations
#
# - One generation, greedy decoding equivalent, `max_tokens=128`. Nothing is
#   concluded about fluency, terminology fidelity, or memory behaviour at
#   longer sequence lengths.
# - The raw output includes trailing `<end_of_turn>` tokens because the smoke
#   harness does not yet wire the tokenizer's EOS into the generation stop
#   condition. This is cosmetic for Task 0; Task 7's `MlxTranslator` will
#   stop on EOS properly.
# - `whoami` was called over the network; subsequent notebooks should not
#   depend on it. The token itself was never printed or stored.
# - Peak memory is MLX's Metal-backend peak, process-wide: it covers model
#   weights plus KV cache for this short generation; longer contexts will
#   cost more.
#

# %% [markdown]
# ## Conclusions and decisions
#
# - The base model path works end-to-end on this Mac (4-bit load, chat
#   template, generate) with ample headroom. Recorded in
#   `docs/decisions.md` (Task 0 section) and the peak-memory value above.
# - Prompt template format for TranslateGemma-4B (the plain `(en)` /
#   `(nl)` template produced by `tokenizer.apply_chat_template`) is captured
#   in the cell above and will be the starting prompt for Task 7's
#   bake-off.
# - The structured `source_lang_code` / `target_lang_code` message form is
#   not required for the 4-bit MLX port; the plain-text fallback is enough.
#   Noted in `docs/decisions.md` for Task 7.
#

# %% [markdown]
# ## Hand-off
#
# - Next notebook: `01_data_preparation.ipynb` (Task 1). It consumes nothing
#   from this one at runtime.
# - What Task 1 must know: `termtune.config.DATA_DIR` and
#   `termtune.config.RESULTS_DIR` exist, `config.SEED == 13`, and
#   `require_env` is the only sanctioned way to read tokens.
#   `scripts/lint_notebooks.py` is live; every notebook from 01 onwards must
#   satisfy it. `scripts/check_code_style.py` is also live; its rules apply
#   to every code cell.
#

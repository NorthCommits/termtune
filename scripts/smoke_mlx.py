from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import mlx.core as mx
from huggingface_hub import whoami
from mlx_lm import generate, load

from termtune.config import require_env

MODEL_ID = "mlx-community/translategemma-4b-it-4bit"
SRC_SENTENCE = (
    "Take one 20 mg tablet by mouth once daily, with or without food, preferably in the morning."
)
MAX_TOKENS = 128


def _build_prompt(tokenizer: Any) -> str:
    structured = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": SRC_SENTENCE,
                    "source_lang_code": "en",
                    "target_lang_code": "nl",
                }
            ],
        }
    ]
    try:
        prompt = tokenizer.apply_chat_template(
            structured, add_generation_prompt=True, tokenize=False
        )
        return str(prompt)
    except Exception as exc:
        # why: 4-bit MLX port rejects the upstream 27B structured form; plain-text template is the documented fallback.
        print(f"[smoke] structured template failed ({exc!r}); using plain message")
        plain = [
            {
                "role": "user",
                "content": f"Translate from English to Dutch:\n{SRC_SENTENCE}",
            }
        ]
        prompt = tokenizer.apply_chat_template(plain, add_generation_prompt=True, tokenize=False)
        return str(prompt)


def main() -> int:
    token = require_env("HF_TOKEN")
    try:
        account = whoami(token=token).get("name", "<unknown>")
    except Exception as exc:
        print(f"[smoke] huggingface_hub.whoami failed: {exc!r}", file=sys.stderr)
        return 2
    print(f"[smoke] HF account OK: {account}")

    print(f"[smoke] loading {MODEL_ID} (first run downloads ~2 GB) ...")
    t0 = time.perf_counter()
    try:
        loaded = load(MODEL_ID)
        model, tokenizer = loaded[0], loaded[1]
    except Exception as exc:
        print(
            "[smoke] load failed. If the model is gated, accept the Gemma licence at:\n"
            "  https://huggingface.co/google/translategemma-4b-it\n"
            f"  (upstream of the 4-bit MLX port: https://huggingface.co/{MODEL_ID})\n"
            f"Underlying error: {exc!r}",
            file=sys.stderr,
        )
        return 3
    print(f"[smoke] loaded in {time.perf_counter() - t0:.1f}s")

    prompt = _build_prompt(tokenizer)
    print("[smoke] rendered prompt:")
    print("--- BEGIN PROMPT ---")
    print(prompt)
    print("--- END PROMPT ---")

    mx.reset_peak_memory()
    text = generate(model, tokenizer, prompt=prompt, max_tokens=MAX_TOKENS, verbose=False)
    peak_gb = mx.get_peak_memory() / 1e9

    print("[smoke] translation (EN to NL):")
    print(text)
    print(f"[smoke] peak memory: {peak_gb:.2f} GB")

    record_path = Path(__file__).resolve().parent.parent / "results" / "smoke_mlx.json"
    record_path.parent.mkdir(parents=True, exist_ok=True)
    record_path.write_text(
        json.dumps(
            {
                "model_id": MODEL_ID,
                "src": SRC_SENTENCE,
                "prompt": prompt,
                "output": text,
                "peak_memory_gb": peak_gb,
                "max_tokens": MAX_TOKENS,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    print(f"[smoke] record written to {record_path}")

    if peak_gb > 8.0:
        print(f"[smoke] WARNING: peak memory {peak_gb:.2f} GB above 8 GB target")
    return 0


if __name__ == "__main__":
    sys.exit(main())

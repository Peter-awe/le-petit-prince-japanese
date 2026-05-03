#!/usr/bin/env python3
"""Fill translations.json with Japanese for every French word in source.txt.

Uses the Anthropic API. Saves incrementally after each batch so you can
stop and resume.

Setup:
  pip install anthropic
  export ANTHROPIC_API_KEY=sk-ant-...
  python3 translate.py
"""
import json
import os
import re
import sys
from pathlib import Path

try:
    import anthropic
except ImportError:
    sys.exit("First install the SDK:  pip install anthropic")

ROOT = Path(__file__).parent
SOURCE = ROOT / "source.txt"
TRANSLATIONS = ROOT / "translations.json"

WORD_RE = re.compile(r"\w+(?:[\-']\w+)*", re.UNICODE)
BATCH_SIZE = 80
MODEL = "claude-haiku-4-5-20251001"  # fast and cheap; swap to sonnet for higher quality

PROMPT_TEMPLATE = """You are translating French words from "Le Petit Prince" into Japanese for a language-learning reader.

Translate each of the French words below to Japanese. Rules:
- Output ONLY a JSON object mapping each input string (verbatim) to its Japanese translation.
- Use natural, concise Japanese.
- For grammatical particles, articles, or pronouns without direct equivalents, give the closest functional gloss in parentheses, e.g. "le" → "〜（定冠詞）".
- Preserve the input string exactly as the JSON key (lowercase, including any apostrophes or hyphens).
- No commentary, no code fences, just the JSON object.

Words: {words_json}"""


def normalize(s: str) -> str:
    return s.replace("’", "'").replace("‘", "'")


def strip_fences(s: str) -> str:
    s = s.strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    return s.strip()


def main() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY in your environment first.")

    text = normalize(SOURCE.read_text(encoding="utf-8"))
    translations = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))

    unique_words = {m.group().lower() for m in WORD_RE.finditer(text)}
    missing = sorted(unique_words - set(translations.keys()))

    print(f"Unique words in source : {len(unique_words):,}")
    print(f"Already translated      : {len(translations):,}")
    print(f"Missing                 : {len(missing):,}")
    if not missing:
        print("Nothing to do.")
        return

    client = anthropic.Anthropic()
    total_batches = (len(missing) + BATCH_SIZE - 1) // BATCH_SIZE

    for batch_idx in range(total_batches):
        batch = missing[batch_idx * BATCH_SIZE : (batch_idx + 1) * BATCH_SIZE]
        prompt = PROMPT_TEMPLATE.format(
            words_json=json.dumps(batch, ensure_ascii=False)
        )

        try:
            msg = client.messages.create(
                model=MODEL,
                max_tokens=8192,
                messages=[{"role": "user", "content": prompt}],
            )
            response = strip_fences(msg.content[0].text)
            new_entries = json.loads(response)
        except Exception as e:
            print(f"  Batch {batch_idx + 1}/{total_batches}: failed ({e}); skipping")
            continue

        if not isinstance(new_entries, dict):
            print(f"  Batch {batch_idx + 1}/{total_batches}: unexpected format; skipping")
            continue

        translations.update(new_entries)
        TRANSLATIONS.write_text(
            json.dumps(translations, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        print(
            f"  Batch {batch_idx + 1}/{total_batches}: "
            f"+{len(new_entries)} ({len(translations)} total)"
        )

    print("\nDone. Now run:  python3 build.py")


if __name__ == "__main__":
    main()

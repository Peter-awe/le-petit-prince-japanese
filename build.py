#!/usr/bin/env python3
"""Build index.html from source.txt and translations.json.

Each French word is wrapped in a <ruby> element with the Japanese
translation pre-loaded into <rt>. The frontend toggles visibility on click.
"""
import re
import json
from pathlib import Path
from html import escape

ROOT = Path(__file__).parent
SOURCE = ROOT / "source.txt"
TRANSLATIONS = ROOT / "translations.json"
OUTPUT = ROOT / "index.html"

CHAPTER_RE = re.compile(r"^(?:PREMIER\s+CHAPITRE|CHAPITRE\s+[IVXLCDM]+)\s*$")
WORD_RE = re.compile(r"\w+(?:[\-']\w+)*", re.UNICODE)


def normalize(s: str) -> str:
    return s.replace("’", "'").replace("‘", "'")


def lookup(token: str, translations: dict) -> str:
    """Look up a word, falling back to the post-apostrophe stem if needed."""
    key = token.lower()
    if key in translations:
        return translations[key]
    if "'" in key:
        suffix = key.split("'", 1)[1]
        if suffix in translations:
            return translations[suffix]
    return ""


def tokenize(text: str):
    """Yield (chunk, is_word) tuples that together reconstruct text."""
    pos = 0
    for m in WORD_RE.finditer(text):
        if m.start() > pos:
            yield text[pos:m.start()], False
        yield m.group(), True
        pos = m.end()
    if pos < len(text):
        yield text[pos:], False


def render_paragraph(text: str, translations: dict, next_id) -> str:
    parts = []
    for chunk, is_word in tokenize(text):
        if not is_word:
            parts.append(escape(chunk))
            continue
        ja = lookup(chunk, translations)
        rt_text = ja if ja else "?"
        parts.append(
            f'<ruby class="word" data-id="{next_id()}" '
            f'data-ja="{escape(ja, quote=True)}">'
            f"{escape(chunk)}<rt>{escape(rt_text)}</rt></ruby>"
        )
    return "".join(parts)


def main() -> None:
    raw = normalize(SOURCE.read_text(encoding="utf-8"))
    translations = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))

    counter = [0]

    def next_id() -> int:
        i = counter[0]
        counter[0] += 1
        return i

    # Stats for reporting
    total_words = 0
    translated_words = 0
    for m in WORD_RE.finditer(raw):
        total_words += 1
        if lookup(m.group(), translations):
            translated_words += 1

    paragraphs_html = []
    for chunk in re.split(r"\n\s*\n", raw):
        chunk = chunk.strip()
        if not chunk:
            continue
        if CHAPTER_RE.match(chunk):
            paragraphs_html.append(f"<h2>{escape(chunk)}</h2>")
        else:
            paragraphs_html.append(
                f"<p>{render_paragraph(chunk, translations, next_id)}</p>"
            )

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Le Petit Prince — French → Japanese Reader</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header>
  <h1>Le Petit Prince</h1>
  <p class="subtitle">Click any French word to reveal its Japanese translation.
  Translations stay visible and are remembered the next time you open the page.</p>
  <div class="controls">
    <button id="theme-btn" type="button">Dark mode</button>
    <button id="reset-btn" type="button">Reset all translations</button>
    <span class="stats">{translated_words:,} / {total_words:,} word occurrences in dictionary</span>
  </div>
</header>
<main>
<article id="book">
{chr(10).join(paragraphs_html)}
</article>
</main>
<script src="app.js"></script>
</body>
</html>
"""

    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Built {OUTPUT.name} ({OUTPUT.stat().st_size:,} bytes)")
    print(f"  Word occurrences: {total_words:,}")
    print(f"  With translations: {translated_words:,} "
          f"({100 * translated_words / total_words:.1f}%)")


if __name__ == "__main__":
    main()

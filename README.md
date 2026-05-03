# Le Petit Prince — French → Japanese Reader

A static web page that lets you read *Le Petit Prince* in French and click any
word to reveal its Japanese translation as a ruby annotation above the word.
Translations stay visible and are remembered the next time you open the page
(`localStorage`).

## Live preview

```bash
python3 build.py
open index.html
```

That's it — no server, no backend. Works as a `file://` URL.

## How it works

1. `source.txt` is the French text.
2. `translations.json` is a flat dictionary: `{"renard": "キツネ", ...}`. Keys are lowercased French words.
3. `build.py` tokenizes the text, wraps every word in `<ruby class="word">renard<rt>キツネ</rt></ruby>`, and writes `index.html`.
4. `app.js` toggles a `.translated` class on click and persists which words are revealed in `localStorage`.
5. CSS hides `<rt>` by default (`visibility: hidden`) and shows it when `.translated` is set, so layout stays stable.

## Filling in translations

The shipped `translations.json` covers ~280 of the most common French words by hand. Words without a translation render as `?` when clicked. To translate the rest with the Anthropic API:

```bash
pip install anthropic
export ANTHROPIC_API_KEY=sk-ant-...
python3 translate.py     # batches missing words, ~80 per API call, saves incrementally
python3 build.py         # regenerate index.html with the new translations
```

The default model is `claude-haiku-4-5-20251001` (fast, cheap). Edit `MODEL` in `translate.py` to switch to Sonnet for higher quality.

Cost estimate for the full book (~5,000 unique surface forms): well under \$1 on Haiku.

## Deploying to GitHub Pages

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin git@github.com:Peter-awe/le-petit-prince-japanese.git
git push -u origin main
```

Then on GitHub: **Settings → Pages → Source: `main` branch / root**. Your reader will be live at:

```
https://peter-awe.github.io/le-petit-prince-japanese/
```

## Tokenization notes

- Contractions stay together: `j'ai`, `qu'est-ce`, `peut-être`, `dessine-moi` are each one clickable unit.
- Lookups are case-insensitive.
- If a contraction like `j'avais` isn't in the dictionary, `build.py` falls back to looking up the post-apostrophe stem (`avais`).
- Curly quotes (`’`) in the source are normalized to ASCII `'` before tokenizing.

## Files

| File               | Purpose                                                      |
|--------------------|--------------------------------------------------------------|
| `source.txt`       | French text of *Le Petit Prince*.                            |
| `translations.json`| French → Japanese dictionary (lowercased keys).              |
| `build.py`         | Renders `source.txt` + `translations.json` → `index.html`.   |
| `translate.py`     | Calls the Claude API to fill in any missing translations.    |
| `index.html`       | Generated. Do not edit by hand.                              |
| `style.css`        | Page styling and ruby annotation rules.                      |
| `app.js`           | Click handler + `localStorage` persistence + reset button.   |

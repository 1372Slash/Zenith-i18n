# Zenith-i18n

Community translations and shared online translation catalog for [Zenith](https://github.com/1372Slash/Zenith).

Translations merged into `translations/` are automatically validated and indexed into `index.json`, making them immediately downloadable inside the Zenith app under **Settings → Appearance → Language → Translation contributions → Community catalog**.

## How to contribute a translation

### Option 1: Pull Request (fastest)
1. Download the latest English template: **[`en.json`](en.json)** (or open an existing file in [`translations/`](translations/)).
2. Translate the values inside `"strings"` into your target language:
   - Keep all JSON keys unchanged.
   - Set `"locale"` (valid BCP-47 tag such as `ru`, `id`, `pt-BR`), `"name"` (native language name), and `"author"`.
   - Keep every placeholder such as `%1$s`, `%1$d`, `%2$d`, or `{count}` intact.
3. Save the file as `translations/<locale>.json` (filename must match `"locale"`).
4. Open a Pull Request. GitHub Actions will automatically validate JSON syntax and placeholders.

### Option 2: GitHub Issue
Not comfortable with Pull Requests? Open a [Translation Issue](../../issues/new/choose) and attach your `.json` or compiled `.txt` export from the Zenith app.

## Catalog endpoints
- `index.json` (raw): `https://raw.githubusercontent.com/1372Slash/Zenith-i18n/main/index.json`
- `index.json` (CDN): `https://cdn.jsdelivr.net/gh/1372Slash/Zenith-i18n@main/index.json`

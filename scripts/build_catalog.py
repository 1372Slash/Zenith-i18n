import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN_FILE = ROOT / "en.json"
TRANSLATIONS_DIR = ROOT / "translations"
INDEX_FILE = ROOT / "index.json"

LOCALE_RE = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$")
PLACEHOLDER_RE = re.compile(r"%[0-9]*[$]?[a-zA-Z]|[{][a-zA-Z0-9_]+[}]")


def placeholders(text: str) -> set[str]:
    return set(PLACEHOLDER_RE.findall(text))


def git_last_updated(path: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cI", "--", str(path)],
            cwd=ROOT,
            text=True,
        ).strip()
        if out:
            return out
    except Exception:
        pass
    return ""


def main() -> int:
    check_only = "--check" in sys.argv
    en_data = json.loads(EN_FILE.read_text(encoding="utf-8"))
    base_strings: dict[str, str] = en_data["strings"]
    total = len(base_strings)

    errors: list[str] = []
    entries = []

    for file in sorted(TRANSLATIONS_DIR.glob("*.json")):
        raw_bytes = file.read_bytes()
        try:
            data = json.loads(raw_bytes.decode("utf-8"))
        except Exception as e:
            errors.append(f"{file.name}: Invalid JSON ({e})")
            continue

        locale = str(data.get("locale", "")).strip()
        if not LOCALE_RE.match(locale):
            errors.append(f"{file.name}: Invalid locale tag '{locale}'")
        if file.stem != locale:
            errors.append(f"{file.name}: Filename must match locale '{locale}.json'")

        name = str(data.get("name", "")).strip()
        author = str(data.get("author", "")).strip()
        if not name:
            errors.append(f"{file.name}: Missing 'name'")
        if not author:
            errors.append(f"{file.name}: Missing 'author'")

        strings = data.get("strings", {})
        if not isinstance(strings, dict):
            errors.append(f"{file.name}: 'strings' must be an object")
            continue

        translated = 0
        for key, src_val in base_strings.items():
            tr_val = strings.get(key)
            if isinstance(tr_val, str) and tr_val.strip():
                translated += 1
                src_ph = placeholders(src_val)
                tr_ph = placeholders(tr_val)
                if src_ph != tr_ph:
                    errors.append(
                        f"{file.name} [{key}]: placeholder mismatch "
                        f"(expected {sorted(src_ph)}, got {sorted(tr_ph)})"
                    )

        sha256 = hashlib.sha256(raw_bytes).hexdigest()
        entries.append(
            {
                "locale": locale,
                "name": name,
                "author": author,
                "notes": str(data.get("notes", "")).strip(),
                "version": int(data.get("version", 1)),
                "translated": translated,
                "total": total,
                "percent": int((translated / total) * 100) if total else 0,
                "sha256": sha256,
                "updatedAt": git_last_updated(file),
                "file": f"translations/{file.name}",
            }
        )

    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f" - {err}", file=sys.stderr)
        return 1

    if not check_only:
        index_obj = {
            "schema": 1,
            "baseCount": total,
            "languages": entries,
        }
        INDEX_FILE.write_text(
            json.dumps(index_obj, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Generated index.json with {len(entries)} language(s).")
    else:
        print(f"Validation passed for {len(entries)} language(s).")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

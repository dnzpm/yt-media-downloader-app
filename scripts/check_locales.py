from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")


def main() -> int:
    locales_dir = Path("locales")
    base_path = locales_dir / "es.json"
    if not base_path.is_file():
        print(f"[ERR] No existe {base_path}")
        return 1

    base = json.loads(base_path.read_text(encoding="utf-8"))
    base_keys = set(base.keys())
    errors = 0

    for fp in sorted(locales_dir.glob("*.json")):
        if fp.name == "es.json":
            continue
        data = json.loads(fp.read_text(encoding="utf-8"))
        keys = set(data.keys())
        missing = sorted(base_keys - keys)
        extra = sorted(keys - base_keys)
        if missing:
            print(f"[WARN] {fp.name}: faltan {len(missing)} claves -> {missing[:8]}")
        if extra:
            print(f"[INFO] {fp.name}: claves extra -> {extra[:8]}")
        for k, base_val in base.items():
            if k not in data:
                continue
            expected_vars = set(PLACEHOLDER_RE.findall(base_val))
            got_vars = set(PLACEHOLDER_RE.findall(str(data[k])))
            if expected_vars != got_vars:
                print(f"[ERR] {fp.name}:{k} placeholders distintos: {expected_vars} vs {got_vars}")
                errors += 1

    print("Check locales terminado.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

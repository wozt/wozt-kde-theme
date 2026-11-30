#!/usr/bin/env python3
"""Merge WOZT workbench.colorCustomizations into Devin's settings.json.
Usage: apply-devin.py <graphite|light|ocean|emerald|rose|lime|steam-legacy> [--remove]
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETTINGS = Path.home() / ".config" / "Devin" / "User" / "settings.json"
SCHEMES = {
    "graphite": "graphite", "light": "light", "ocean": "ocean",
    "emerald": "emerald", "rose": "rose", "lime": "lime",
    "steam-legacy": "steam-legacy",
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in SCHEMES:
        sys.exit("usage: apply-devin.py <graphite|light|ocean|emerald|rose|lime|steam-legacy> [--remove]")
    pid = sys.argv[1]
    remove = "--remove" in sys.argv[2:]

    if not SETTINGS.exists():
        sys.exit(f"{SETTINGS} not found")

    data = json.loads(SETTINGS.read_text())
    custom = data.setdefault("workbench.colorCustomizations", {})

    theme_file = ROOT / "devin" / f"{pid}.json"
    if remove:
        theme = json.loads(theme_file.read_text())
        for k in theme["colors"]:
            custom.pop(k, None)
    else:
        theme = json.loads(theme_file.read_text())
        custom.update(theme["colors"])

    if not custom:
        data.pop("workbench.colorCustomizations", None)

    shutil.copy2(SETTINGS, SETTINGS.with_suffix(".json.bak-wozt"))
    SETTINGS.write_text(json.dumps(data, indent=4) + "\n")
    print(("removed" if remove else "applied") + f" WOZT {pid} -> {SETTINGS}")


if __name__ == "__main__":
    main()

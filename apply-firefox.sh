#!/usr/bin/env bash
# Apply a WOZT palette to Firefox via userChrome.css.
# Targets the firefox-esr profile by default; pass a profile name to override.
# Usage: ./apply-firefox.sh <theme-id> [profile-dir-name]
#   theme-id: graphite|light|ocean|emerald|rose|lime|steam-legacy
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
id="${1:-}"
profile="${2:-iw954kas.default-esr}"
case "$id" in
    graphite|light|ocean|emerald|rose|lime|steam-legacy) ;;
    *) echo "usage: $0 <graphite|light|ocean|emerald|rose|lime|steam-legacy> [profile]" >&2; exit 1 ;;
esac

prof="$HOME/.mozilla/firefox/$profile"
[ -d "$prof" ] || { echo "profile not found: $prof" >&2; exit 1; }

mkdir -p "$prof/chrome"
if [ -f "$prof/chrome/userChrome.css" ] && [ ! -f "$prof/chrome/userChrome.css.bak-wozt" ]; then
    cp "$prof/chrome/userChrome.css" "$prof/chrome/userChrome.css.bak-wozt"
fi
cp "$SRC/firefox/$id.userChrome.css" "$prof/chrome/userChrome.css"

# WOZT internal pages
if [ -f "$prof/chrome/userContent.css" ] && [ ! -f "$prof/chrome/userContent.css.bak-wozt" ]; then
    cp "$prof/chrome/userContent.css" "$prof/chrome/userContent.css.bak-wozt"
fi
cp "$SRC/firefox/$id.userContent.css" "$prof/chrome/wozt-userContent.css"
# CSS imports must precede ordinary rules; preserve existing custom CSS.
python3 - "$prof/chrome/userContent.css" <<'PYCONTENT'
from pathlib import Path
import sys
p=Path(sys.argv[1]); s=p.read_text() if p.exists() else ''
line='@import url("wozt-userContent.css");'
if line not in s: p.write_text(line+'\n'+s)
PYCONTENT

# Required pref so Firefox loads userChrome.css (user.js survives updates)
userjs="$prof/user.js"
touch "$userjs"
if ! grep -q "toolkit.legacyUserProfileCustomizations.stylesheets" "$userjs"; then
    echo 'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);' >> "$userjs"
fi

echo "Applied WOZT $id to Firefox profile '$profile'."
echo "Restart Firefox (or about:profiles -> restart) to see it."

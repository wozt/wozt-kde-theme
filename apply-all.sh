#!/usr/bin/env bash
# Apply a WOZT theme everywhere (KDE + GTK + Devin + Firefox),
# or restore defaults with: apply-all.sh default
# Usage: ./apply-all.sh <graphite|light|ocean|emerald|rose|lime|steam-legacy|default>
set -uo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
id="${1:-}"

restore_gtk_dir() {
    # $1 = gtk-3.0|gtk-4.0
    local dir="$HOME/.config/$1"
    mkdir -p "$dir"
    if [ -f "$dir/colors.css.bak-wozt" ]; then
        cp "$dir/colors.css.bak-wozt" "$dir/colors.css"
    else
        rm -f "$dir/colors.css"
    fi
    if [ -f "$dir/gtk.css.bak-wozt-full" ]; then
        cp "$dir/gtk.css.bak-wozt-full" "$dir/gtk.css"
    else
        python3 - "$dir/gtk.css" <<'PY'
import re, sys
from pathlib import Path
p = Path(sys.argv[1])
if p.exists():
    s = p.read_text()
    s = re.sub(r'(?m)^@import\s+url\(["\']?(?:colors\.css|wozt-widgets\.css)["\']?\);\s*\n?', '', s)
    p.write_text(s)
PY
    fi
    rm -f "$dir/wozt-widgets.css"
}

if [ "$id" = "default" ]; then
    echo "== Restoring defaults =="

    # KDE / Plasma: Breeze Dark global theme
    if command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
        plasma-apply-lookandfeel -a org.kde.breezedark.desktop 2>/dev/null \
            || lookandfeeltool --apply org.kde.breezedark.desktop 2>/dev/null || true
    fi
    command -v plasma-apply-colorscheme >/dev/null 2>&1 && plasma-apply-colorscheme BreezeDark 2>/dev/null || true
    command -v plasma-apply-desktoptheme >/dev/null 2>&1 && plasma-apply-desktoptheme default 2>/dev/null || true
    if command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
    elif command -v kwriteconfig5 >/dev/null 2>&1; then
        kwriteconfig5 --file kdeglobals --group KDE --key widgetStyle Breeze
    fi
    echo "KDE: Breeze Dark restored"

    # GTK3/GTK4
    restore_gtk_dir gtk-3.0
    restore_gtk_dir gtk-4.0
    # GTK3 titlebar assets
    if [ -d "$HOME/.config/gtk-3.0/assets.bak-wozt" ]; then
        rm -rf "$HOME/.config/gtk-3.0/assets"
        mv "$HOME/.config/gtk-3.0/assets.bak-wozt" "$HOME/.config/gtk-3.0/assets"
    fi
    echo "GTK: restored"

    # Devin
    python3 "$SRC/apply-devin.py" ocean --remove 2>/dev/null || true
    echo "Devin: WOZT colorCustomizations removed"

    # Firefox
    prof="$HOME/.mozilla/firefox/iw954kas.default-esr"
    if [ -d "$prof/chrome" ]; then
        # restore pre-WOZT files if backups exist, else remove ours
        for f in userChrome.css userContent.css; do
            bak="$prof/chrome/$f.bak-wozt"
            if [ -f "$bak" ] && ! grep -q "WOZT" "$bak"; then
                mv "$bak" "$prof/chrome/$f"   # genuine pre-WOZT file: restore
            else
                rm -f "$prof/chrome/$f" "$bak"
            fi
        done
        rm -f "$prof/chrome/wozt-userContent.css"
        # strip WOZT import line if a restored userContent.css contains it
        if [ -f "$prof/chrome/userContent.css" ]; then
            python3 - "$prof/chrome/userContent.css" <<'PY'
import sys
from pathlib import Path
p = Path(sys.argv[1])
lines = [l for l in p.read_text().splitlines()
         if 'wozt-userContent.css' not in l]
p.write_text('\n'.join(lines) + ('\n' if lines else ''))
PY
        fi
        rmdir "$prof/chrome" 2>/dev/null || true
    fi
    echo "Firefox: userChrome/userContent removed"

    # Refresh KDE caches
    command -v kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
    echo "Done. Restart GTK4 apps and Firefox to see defaults."
    exit 0
fi

case "$id" in
    graphite|light|ocean|emerald|rose|lime|steam-legacy) ;;
    *) echo "usage: $0 <graphite|light|ocean|emerald|rose|lime|steam-legacy|default>" >&2; exit 1 ;;
esac

"$SRC/apply.sh" "$id"            # KDE + GTK
python3 "$SRC/apply-devin.py" "$id" 2>/dev/null || true
"$SRC/apply-firefox.sh" "$id" 2>/dev/null || true
echo "Applied WOZT $id everywhere."

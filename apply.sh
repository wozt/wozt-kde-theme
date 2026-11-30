#!/usr/bin/env bash
# Activate a WOZT KDE theme: colorscheme + desktoptheme + Kvantum + global theme.
# Usage: ./apply.sh <graphite|light|ocean|emerald|rose|lime|steam-legacy>
set -euo pipefail

id="${1:-}"
case "$id" in
    graphite)     scheme=WoztGraphite    ;;
    light)        scheme=WoztLight       ;;
    ocean)        scheme=WoztOcean       ;;
    emerald)      scheme=WoztEmerald     ;;
    rose)         scheme=WoztRose        ;;
    lime)         scheme=WoztAppleLime   ;;
    steam-legacy) scheme=WoztSteamLegacy ;;
    *) echo "usage: $0 <graphite|light|ocean|emerald|rose|lime|steam-legacy>" >&2; exit 1 ;;
esac

# Point Kvantum at this theme (preserve other keys in kvantum.kvconfig)
kvdir="$HOME/.config/Kvantum"
mkdir -p "$kvdir"
kvconf="$kvdir/kvantum.kvconfig"
if [ -f "$kvconf" ]; then
    python3 - "$kvconf" "$scheme" <<'EOF'
import re, sys
path, theme = sys.argv[1], sys.argv[2]
text = open(path).read()
if re.search(r"(?m)^theme\s*=", text):
    text = re.sub(r"(?m)^theme\s*=.*$", f"theme={theme}", text, count=1)
else:
    text = "[%General]\ntheme=%s\n\n%s" % (theme, text)
open(path, "w").write(text)
EOF
else
    printf '[%%General]\ntheme=%s\n' "$scheme" > "$kvconf"
fi

if ! find /usr/lib /usr/lib64 -name "libkvantum*" -o -name "kvantum.so" 2>/dev/null | grep -q .; then
    echo "WARNING: Kvantum engine not installed (sudo apt install qt6-style-kvantum)." >&2
    echo "         Qt apps will fall back to the default style." >&2
fi

# Apply everything through the global theme package (also sets widgetStyle=Breeze)
plasma-apply-lookandfeel -a "com.wozt.$id" 2>/dev/null \
    || lookandfeeltool --apply "com.wozt.$id"

# Make sure the standalone components are consistent too
plasma-apply-colorscheme "$scheme" 2>/dev/null || true
plasma-apply-desktoptheme "wozt-$id" 2>/dev/null || true

# WOZT: explicitly select palette-driven Breeze
if command -v kwriteconfig6 >/dev/null 2>&1; then
    kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
elif command -v kwriteconfig5 >/dev/null 2>&1; then
    kwriteconfig5 --file kdeglobals --group KDE --key widgetStyle Breeze
fi

# WOZT native integration v2
if command -v kwriteconfig6 >/dev/null 2>&1; then
    kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
    kwriteconfig6 --file kdeglobals --group General --key ColorScheme "$scheme"
fi
"$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/apply-gtk.sh" "$id"
echo "Applied WOZT $id ($scheme)"

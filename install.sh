#!/usr/bin/env bash
# Install WOZT KDE themes for the current user (no sudo needed).
# Requires: qt6-style-kvantum for the Kvantum widget style
#           (sudo apt install qt6-style-kvantum)
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install_dir() {
    local from="$1" to="$2"
    [ -d "$from" ] || return 0
    mkdir -p "$to"
    cp -r "$from/." "$to/"
    echo "installed: $to"
}

# Color schemes (System Settings > Colors)
install_dir "$SRC/color-schemes" "$HOME/.local/share/color-schemes"

# Plasma desktop themes (panels, dialogs, widgets chrome)
for d in "$SRC"/desktopthemes/*/; do
    [ -d "$d" ] || continue
    install_dir "$d" "$HOME/.local/share/plasma/desktoptheme/$(basename "$d")"
done

# Global themes (System Settings > Global Theme) — one-click full theme
for d in "$SRC"/look-and-feel/*/; do
    [ -d "$d" ] || continue
    install_dir "$d" "$HOME/.local/share/plasma/look-and-feel/$(basename "$d")"
done

# Kvantum widget styles (System Settings > Application Style)
for d in "$SRC"/Kvantum/*/; do
    [ -d "$d" ] || continue
    install_dir "$d" "$HOME/.config/Kvantum/$(basename "$d")"
done

if ! find /usr/lib /usr/lib64 -name "libkvantum*" -o -name "kvantum.so" 2>/dev/null | grep -q .; then
    echo "WARNING: Kvantum engine not found."
    echo "         Install it with: sudo apt install qt6-style-kvantum"
    echo "         (without it, Qt apps will fall back to the default style)"
fi

# Refresh KDE caches so the new themes show up immediately
if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
elif command -v kbuildsycoca5 >/dev/null 2>&1; then
    kbuildsycoca5 --noincremental >/dev/null 2>&1 || true
fi

echo "Done. Activate a theme with: $SRC/apply.sh <theme-id>"
echo "Available ids: graphite light ocean emerald rose lime steam-legacy"

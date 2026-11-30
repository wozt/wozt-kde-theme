#!/usr/bin/env bash
# Apply a WOZT GTK palette (gtk-3.0 + gtk-4.0 colors.css + GTK3 titlebar assets).
# The colorreload-gtk-module live-reloads GTK3 apps; GTK4 apps need a restart.
# Usage: ./apply-gtk.sh <graphite|light|ocean|emerald|rose|lime|steam-legacy>
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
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

for ver in gtk-3.0 gtk-4.0; do
    dir="$HOME/.config/$ver"
    mkdir -p "$dir"
    if [ ! -f "$dir/colors.css.bak-wozt" ]; then
        [ -f "$dir/colors.css" ] && cp "$dir/colors.css" "$dir/colors.css.bak-wozt" || true
    fi
    cp "$SRC/gtk/$scheme.colors.css" "$dir/colors.css"
    echo "gtk-$ver colors.css <- $scheme"
done

# GTK3 client-side titlebar button icons
assets="$HOME/.config/gtk-3.0/assets"
if [ -d "$SRC/gtk/assets/$scheme" ]; then
    mkdir -p "$assets"
    if [ ! -f "$assets/.bak-wozt" ] && [ "$(ls -A "$assets" 2>/dev/null | wc -l)" -gt 0 ]; then
        bak="$HOME/.config/gtk-3.0/assets.bak-wozt"
        [ -d "$bak" ] || cp -r "$assets" "$bak"
    fi
    cp "$SRC/gtk/assets/$scheme/"*.svg "$assets/"
    echo "gtk-3.0 titlebar assets <- $scheme"
fi

echo "Applied WOZT GTK $id ($scheme). GTK3 apps reload live; restart GTK4 apps."

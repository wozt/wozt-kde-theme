#!/usr/bin/env python3
"""Generate KDE Plasma themes (color-scheme, desktoptheme, Kvantum, look-and-feel)
from the WOZT GTK standard JSON palettes.

Usage: python3 tools/generate.py [path-to-themes-dir]
Default themes dir: ../wozt-gtk-standard/examples/themes
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_THEMES = ROOT.parent / "wozt-gtk-standard" / "examples" / "themes"
TEMPLATE = Path(__file__).resolve().parent / "kvantum-template.kvconfig"

# ---------------------------------------------------------------- colors ---

def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "#{:02x}{:02x}{:02x}".format(*[max(0, min(255, int(round(v)))) for v in c])


def rgb2ini(c):
    return ",".join(str(int(round(v))) for v in c)


def lum(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = [f(x) for x in c]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def mix(a, b, t):
    """mix hex a toward hex b, t in [0,1]"""
    ca, cb = hex2rgb(a), hex2rgb(b)
    return rgb2hex([ca[i] + (cb[i] - ca[i]) * t for i in range(3)])


def rgb2hsv(c):
    r, g, b = [v / 255.0 for v in c]
    mx, mn = max(r, g, b), min(r, g, b)
    d = mx - mn
    if mx == mn:
        h = 0.0
    elif mx == r:
        h = ((g - b) / d) % 6
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    h /= 6.0
    s = 0.0 if mx == 0 else d / mx
    return h, s, mx


def hsv2rgb(h, s, v):
    i = int(h * 6)
    f = h * 6 - i
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    r, g, b = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i % 6]
    return rgb2hex([r * 255, g * 255, b * 255])


def positive_color(accent):
    """A 'success green' derived from the accent's saturation/value."""
    h, s, v = rgb2hsv(hex2rgb(accent))
    return hsv2rgb(0.38, max(0.35, min(s, 0.75)), max(0.45, min(v, 0.85)))


def visited_color(accent, muted):
    return mix(accent, muted, 0.55)


def on_color(bg):
    """Readable foreground on bg: near-black or white."""
    return "#1c1c22" if lum(hex2rgb(bg)) > 0.45 else "#ffffff"


# ------------------------------------------------------- derived palette ---

def derive(p):
    d = dict(p)
    d["on_accent"] = on_color(p["accent"])
    d["on_selection"] = on_color(p["accent"])
    d["positive"] = positive_color(p["accent"])
    d["visited"] = visited_color(p["accent"], p["muted"])
    d["accent_alt"] = mix(p["accent"], "#ffffff", 0.22)
    d["title_inactive"] = mix(p["panel"], p["background"], 0.55)
    return d


# ------------------------------------------------------ colorscheme file ---

FG_KEYS = ["ForegroundNormal", "ForegroundInactive", "ForegroundLink",
           "ForegroundNegative", "ForegroundNeutral", "ForegroundPositive",
           "ForegroundActive", "ForegroundVisited"]


def fg_set(d, normal=None, inactive=None, link=None, negative=None,
           neutral=None, positive=None, active=None, visited=None):
    vals = {
        "ForegroundNormal": normal or d["text"],
        "ForegroundInactive": inactive or d["muted"],
        "ForegroundLink": link or d["accent"],
        "ForegroundNegative": negative or d["negative"],
        "ForegroundNeutral": neutral or d["negative"],
        "ForegroundPositive": positive or d["positive"],
        "ForegroundActive": active or d["accent"],
        "ForegroundVisited": visited or d["visited"],
    }
    return vals


GROUPS = [
    # (section, bg, alt)
    ("Button", "button", "hover"),
    ("Complementary", "entry", "background"),
    ("Header", "panel", "hover"),
    ("Header][Inactive", "background", "entry"),
    ("Selection", "accent", "accent_alt"),
    ("Tooltip", "panel", "button"),
    ("View", "background", "entry"),
    ("Window", "panel", "hover"),
]


def group_block(d, section, bg_key, alt_key):
    lines = [f"[Colors:{section}]"]
    if section == "Selection":
        fg = fg_set(d, normal=d["on_selection"], inactive=d["on_selection"],
                    link=d["on_selection"], negative=d["on_selection"],
                    neutral=d["on_selection"], positive=d["on_selection"],
                    active=d["on_selection"], visited=d["on_selection"])
    else:
        fg = fg_set(d)
    lines.append(f"BackgroundAlternate={rgb2ini(hex2rgb(d[alt_key]))}")
    lines.append(f"BackgroundNormal={rgb2ini(hex2rgb(d[bg_key]))}")
    for k in ["DecorationFocus", "DecorationHover"]:
        lines.append(f"{k}={rgb2ini(hex2rgb(d['accent']))}")
    for k in FG_KEYS:
        lines.append(f"{k}={rgb2ini(hex2rgb(fg[k]))}")
    return "\n".join(lines)


COLOR_EFFECTS = """[ColorEffects:Disabled]
Color=56,56,56
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=112,111,110
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0
"""


def colorscheme_text(d, scheme_id, display_name):
    parts = [COLOR_EFFECTS]
    for section, bg, alt in GROUPS:
        parts.append(group_block(d, section, bg, alt))
    parts.append(f"""[General]
ColorScheme={scheme_id}
Name={display_name}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={rgb2ini(hex2rgb(d['panel']))}
activeBlend={rgb2ini(hex2rgb(d['accent']))}
activeForeground={rgb2ini(hex2rgb(d['text']))}
inactiveBackground={rgb2ini(hex2rgb(d['title_inactive']))}
inactiveBlend={rgb2ini(hex2rgb(d['border']))}
inactiveForeground={rgb2ini(hex2rgb(d['muted']))}""")
    return "\n\n".join(parts) + "\n"


# ------------------------------------------------------------- Kvantum ------

def kvconfig_text(d, theme_name):
    tpl = TEMPLATE.read_text()
    # GeneralColors block: explicit per-key mapping
    gmap = {
        "window.color": d["entry"],
        "base.color": d["background"],
        "alt.base.color": d["panel"],
        "button.color": d["button"],
        "light.color": d["hover"],
        "mid.light.color": d["active"],
        "dark.color": d["entry"],
        "mid.color": d["background"],
        "highlight.color": d["accent"],
        "inactive.highlight.color": d["active"],
        "text.color": d["text"],
        "window.text.color": d["text"],
        "button.text.color": d["text"],
        "disabled.text.color": d["muted"] + "78",
        "tooltip.text.color": d["text"],
        "highlight.text.color": d["on_accent"],
        "inactive.highlight.text.color": d["text"],
        "link.color": d["accent"],
        "link.visited.color": d["visited"],
        "progress.indicator.text.color": d["on_accent"],
    }

    def sub_general(m):
        key = m.group(1)
        if key in gmap:
            return f"{key}={gmap[key]}"
        return m.group(0)

    tpl = re.sub(r"(?m)^([A-Za-z.]+)=#[0-9a-fA-F]{6,8}$", sub_general, tpl)
    tpl = re.sub(r"(?m)^progress\.indicator\.text\.color=white$",
                 f"progress.indicator.text.color={d['on_accent']}", tpl)
    # remaining text.*.color tokens
    tpl = tpl.replace("#cbbfbfc0", d["text"] + "c0")
    tpl = re.sub(r"#cbbfbf([0-9a-fA-F]{2})?", lambda m: d["text"] + (m.group(1) or ""), tpl)
    tpl = tpl.replace("#ffffff", d["on_accent"])
    tpl = tpl.replace("#f0544c", d["accent"])
    tpl = tpl.replace("#0057AE", d["accent"])
    tpl = tpl.replace("#452886", d["visited"])
    tpl = tpl.replace("#262626", d["background"])
    tpl = tpl.replace("#222222", d["entry"])
    tpl = tpl.replace("author=zquestz", "author=wozt")
    tpl = tpl.replace("comment=A minimalistic Aliz dark theme inspired by the Celestial GTK theme",
                      f"comment=WOZT {theme_name} Kvantum theme")
    return tpl


# --------------------------------------------------------------- emit -------

def metadata_json(plugin_id, name, description, lnf=False):
    kplugin = {
        "Authors": [{"Name": "wozt"}],
        "Category": "",
        "Description": description,
        "Id": plugin_id,
        "License": "CC0-1.0",
        "Name": name,
        "Version": "1.0",
        "Website": "https://github.com/wozt/wozt-kde-themes",
    }
    if lnf:
        return json.dumps({"KPackageStructure": "Plasma/LookAndFeel",
                           "KPlugin": kplugin}, indent=4) + "\n"
    kplugin["EnabledByDefault"] = True
    return json.dumps({"KPlugin": kplugin, "X-Plasma-API": "5.0"},
                      indent=4) + "\n"


PLASMARC = """[Wallpaper]
defaultWallpaperTheme=Next
defaultFileSuffix=.png
defaultWidth=1920
defaultHeight=1080

[ContrastEffect]
enabled=true
contrast=0.2
intensity=0.6
saturation=10

[AdaptiveTransparency]
enabled=true
"""


def emit(theme):
    pid = theme["id"]
    name = theme["name"]
    scheme_id = f"Wozt{name.replace(' ', '')}"
    dt_id = f"wozt-{pid}"
    lnf_id = f"com.wozt.{pid}"
    kv_name = scheme_id
    d = derive(theme["colors"])

    cs_dir = ROOT / "color-schemes"
    cs_dir.mkdir(exist_ok=True)
    cs_text = colorscheme_text(d, scheme_id, f"WOZT {name}")
    (cs_dir / f"{scheme_id}.colors").write_text(cs_text)

    dt_dir = ROOT / "desktopthemes" / dt_id
    (dt_dir / "widgets").mkdir(parents=True, exist_ok=True)
    (dt_dir / "dialogs").mkdir(exist_ok=True)
    (dt_dir / "colors").write_text(cs_text)
    (dt_dir / "plasmarc").write_text(PLASMARC)
    (dt_dir / "metadata.json").write_text(
        metadata_json(dt_id, f"WOZT {name}",
                      f"WOZT {name} Plasma desktop theme"))

    kv_dir = ROOT / "Kvantum" / kv_name
    kv_dir.mkdir(parents=True, exist_ok=True)
    (kv_dir / f"{kv_name}.kvconfig").write_text(kvconfig_text(d, name))

    lnf_dir = ROOT / "look-and-feel" / lnf_id
    (lnf_dir / "contents" / "colors").parent.mkdir(parents=True, exist_ok=True)
    (lnf_dir / "metadata.json").write_text(
        metadata_json(lnf_id, f"WOZT {name}",
                      f"WOZT {name} global theme", lnf=True))
    (lnf_dir / "contents" / "colors").write_text(cs_text)
    (lnf_dir / "contents" / "defaults").write_text(f"""[kdeglobals][KDE]
widgetStyle=kvantum

[kdeglobals][General]
ColorScheme={scheme_id}

[kdeglobals][Icons]
Theme=breeze

[plasmarc][Theme]
name={dt_id}

[kwinrc][org.kde.kdecoration2]
library=org.kde.breeze
theme=Breeze
""")
    print(f"generated {pid}: {scheme_id}, {dt_id}, {kv_name}, {lnf_id}")


def main():
    themes_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_THEMES
    for f in sorted(themes_dir.glob("*.json")):
        emit(json.loads(f.read_text()))


if __name__ == "__main__":
    main()

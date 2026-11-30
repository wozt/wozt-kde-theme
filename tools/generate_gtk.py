#!/usr/bin/env python3
"""Generate GTK colors.css + titlebar SVG assets + Devin/VS Code color
customizations from the WOZT GTK standard palettes.

Usage: python3 tools/generate_gtk.py [path-to-themes-dir]
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import (derive, hex2rgb, rgb2hex, mix, lum, on_color,
                      positive_color, visited_color, DEFAULT_THEMES)

GTK3_CFG = Path.home() / ".config" / "gtk-3.0"
ASSETS_SRC = GTK3_CFG / "assets"
OUT_GTK = ROOT / "gtk"
OUT_DEVIN = ROOT / "devin"
OUT_FIREFOX = ROOT / "firefox"


def hx(c):
    return rgb2hex(hex2rgb(c)) if isinstance(c, str) else c


def hls(c):
    import colorsys
    r, g, b = [v / 255.0 for v in hex2rgb(c)]
    return colorsys.rgb_to_hls(r, g, b)


def hls2hex(h, l, s):
    import colorsys
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return rgb2hex([r * 255, g * 255, b * 255])


def hls_adjust(c, dl=0.0, ds=1.0):
    h, l, s = hls(c)
    return hls2hex(h, min(0.95, max(0.02, l + dl)), max(0.0, min(1.0, s * ds)))


# Exact key order of the reference colors.css
KEY_ORDER = [
    "borders", "content_view_bg",
    "error_color_backdrop", "error_color",
    "error_color_insensitive_backdrop", "error_color_insensitive",
    "insensitive_base_color", "insensitive_base_fg_color", "insensitive_bg_color",
    "insensitive_borders", "insensitive_fg_color",
    "insensitive_selected_bg_color", "insensitive_selected_fg_color",
    "insensitive_unfocused_bg_color", "insensitive_unfocused_fg_color",
    "insensitive_unfocused_selected_bg_color", "insensitive_unfocused_selected_fg_color",
    "link_color", "link_visited_color",
    "success_color_backdrop", "success_color",
    "success_color_insensitive_backdrop", "success_color_insensitive",
    "theme_base_color", "theme_bg_color",
    "theme_button_background_backdrop", "theme_button_background_backdrop_insensitive",
    "theme_button_background_insensitive", "theme_button_background_normal",
    "theme_button_decoration_focus_backdrop", "theme_button_decoration_focus_backdrop_insensitive",
    "theme_button_decoration_focus", "theme_button_decoration_focus_insensitive",
    "theme_button_decoration_hover_backdrop", "theme_button_decoration_hover_backdrop_insensitive",
    "theme_button_decoration_hover", "theme_button_decoration_hover_insensitive",
    "theme_button_foreground_active_backdrop", "theme_button_foreground_active_backdrop_insensitive",
    "theme_button_foreground_active", "theme_button_foreground_active_insensitive",
    "theme_button_foreground_backdrop", "theme_button_foreground_backdrop_insensitive",
    "theme_button_foreground_insensitive", "theme_button_foreground_normal",
    "theme_fg_color",
    "theme_header_background_backdrop", "theme_header_background", "theme_header_background_light",
    "theme_header_foreground_backdrop", "theme_header_foreground",
    "theme_header_foreground_insensitive_backdrop", "theme_header_foreground_insensitive",
    "theme_hovering_selected_bg_color", "theme_selected_bg_color", "theme_selected_fg_color",
    "theme_text_color",
    "theme_titlebar_background_backdrop", "theme_titlebar_background", "theme_titlebar_background_light",
    "theme_titlebar_foreground_backdrop", "theme_titlebar_foreground",
    "theme_titlebar_foreground_insensitive_backdrop", "theme_titlebar_foreground_insensitive",
    "theme_unfocused_base_color", "theme_unfocused_bg_color", "theme_unfocused_fg_color",
    "theme_unfocused_selected_bg_color_alt", "theme_unfocused_selected_bg_color",
    "theme_unfocused_selected_fg_color", "theme_unfocused_text_color",
    "theme_unfocused_view_bg_color", "theme_unfocused_view_text_color",
    "theme_view_active_decoration_color", "theme_view_hover_decoration_color",
    "tooltip_background", "tooltip_border", "tooltip_text",
    "unfocused_borders", "unfocused_insensitive_borders",
    "warning_color_backdrop", "warning_color",
    "warning_color_insensitive_backdrop", "warning_color_insensitive",
]


def gtk_colors(d):
    """Return dict key -> hex for the 84 *_breeze vars."""
    bg, panel, entry = d["background"], d["panel"], d["entry"]
    border, text, muted = d["border"], d["text"], d["muted"]
    accent, button, hover, active = d["accent"], d["button"], d["hover"], d["active"]
    neg = d["negative"]
    on_acc = d["on_accent"]
    pos, vis = d["positive"], d["visited"]

    borders = hls_adjust(border, dl=0.055, ds=0.55)
    insens_borders = mix(borders, bg, 0.58)
    insens_fg = mix(text, bg, 0.64)
    insens_base_fg = mix(text, bg, 0.67)
    insens_bg = mix(panel, "#000000", 0.045)
    insens_base = mix(bg, "#000000", 0.05)
    btn_insens_bg = mix(button, "#000000", 0.06)
    btn_insens_fg = mix(text, bg, 0.60)
    btn_backdrop_insens_fg = mix(text, bg, 0.60)
    dec_insens = mix(accent, bg, 0.575)
    unf_sel_bg = mix(accent, bg, 0.75)
    err_insens = mix(neg, bg, 0.665)
    ok_insens = mix(pos, bg, 0.675)
    unf_view_bg = insens_base
    unf_view_fg = insens_base_fg

    C = {}
    def s(name, val):
        C[name] = hx(val)

    s("borders", borders)
    s("content_view_bg", bg)
    s("error_color_backdrop", neg)
    s("error_color", neg)
    s("error_color_insensitive_backdrop", err_insens)
    s("error_color_insensitive", err_insens)
    s("insensitive_base_color", insens_base)
    s("insensitive_base_fg_color", insens_base_fg)
    s("insensitive_bg_color", insens_bg)
    s("insensitive_borders", insens_borders)
    s("insensitive_fg_color", insens_fg)
    s("insensitive_selected_bg_color", insens_bg)
    s("insensitive_selected_fg_color", insens_fg)
    s("insensitive_unfocused_bg_color", insens_bg)
    s("insensitive_unfocused_fg_color", insens_fg)
    s("insensitive_unfocused_selected_bg_color", insens_bg)
    s("insensitive_unfocused_selected_fg_color", insens_fg)
    s("link_color", accent)
    s("link_visited_color", vis)
    s("success_color_backdrop", pos)
    s("success_color", pos)
    s("success_color_insensitive_backdrop", ok_insens)
    s("success_color_insensitive", ok_insens)
    s("theme_base_color", bg)
    s("theme_bg_color", panel)
    s("theme_button_background_backdrop", button)
    s("theme_button_background_backdrop_insensitive", btn_insens_bg)
    s("theme_button_background_insensitive", btn_insens_bg)
    s("theme_button_background_normal", button)
    s("theme_button_decoration_focus_backdrop", accent)
    s("theme_button_decoration_focus_backdrop_insensitive", dec_insens)
    s("theme_button_decoration_focus", accent)
    s("theme_button_decoration_focus_insensitive", dec_insens)
    s("theme_button_decoration_hover_backdrop", accent)
    s("theme_button_decoration_hover_backdrop_insensitive", dec_insens)
    s("theme_button_decoration_hover", accent)
    s("theme_button_decoration_hover_insensitive", dec_insens)
    s("theme_button_foreground_active_backdrop", text)
    s("theme_button_foreground_active_backdrop_insensitive", insens_fg)
    s("theme_button_foreground_active", on_acc)
    s("theme_button_foreground_active_insensitive", insens_fg)
    s("theme_button_foreground_backdrop", text)
    s("theme_button_foreground_backdrop_insensitive", btn_backdrop_insens_fg)
    s("theme_button_foreground_insensitive", btn_insens_fg)
    s("theme_button_foreground_normal", text)
    s("theme_fg_color", text)
    for pre in ("theme_header", "theme_titlebar"):
        s(f"{pre}_background_backdrop", bg)
        s(f"{pre}_background", panel)
        s(f"{pre}_background_light", panel)
        s(f"{pre}_foreground_backdrop", text)
        s(f"{pre}_foreground", text)
        s(f"{pre}_foreground_insensitive_backdrop", text)
        s(f"{pre}_foreground_insensitive", text)
    # reorder header/titlebar to match KEY_ORDER (header fully before titlebar)
    for pre in ("theme_hovering_selected_bg_color", "theme_selected_bg_color",
                "theme_selected_fg_color", "theme_text_color"):
        pass
    s("theme_hovering_selected_bg_color", accent)
    s("theme_selected_bg_color", accent)
    s("theme_selected_fg_color", on_acc)
    s("theme_text_color", text)
    s("theme_unfocused_base_color", bg)
    s("theme_unfocused_bg_color", panel)
    s("theme_unfocused_fg_color", text)
    s("theme_unfocused_selected_bg_color_alt", unf_sel_bg)
    s("theme_unfocused_selected_bg_color", unf_sel_bg)
    s("theme_unfocused_selected_fg_color", text)
    s("theme_unfocused_text_color", text)
    s("theme_unfocused_view_bg_color", unf_view_bg)
    s("theme_unfocused_view_text_color", unf_view_fg)
    s("theme_view_active_decoration_color", accent)
    s("theme_view_hover_decoration_color", accent)
    s("tooltip_background", panel)
    s("tooltip_border", borders)
    s("tooltip_text", text)
    s("unfocused_borders", borders)
    s("unfocused_insensitive_borders", insens_borders)
    s("warning_color_backdrop", neg)
    s("warning_color", neg)
    s("warning_color_insensitive_backdrop", err_insens)
    s("warning_color_insensitive", err_insens)

    return {k: C[k] for k in KEY_ORDER}


def colors_css(d):
    C = gtk_colors(d)
    return "".join(f"@define-color {k}_breeze {v};\n" for k, v in C.items())


# ------------------------------------------------------------- assets -------

ASSET_COLOR_MAP = lambda d: {
    "#dce7f1": d["text"],
    "#192532": d["panel"],
    "#151e2a": mix(d["panel"], d["background"], 0.55),
    "#3e4b59": mix(d["border"], d["text"], 0.08),
    "#545f6b": mix(d["border"], d["text"], 0.16),
    "#9fb5c8": d["muted"],
    "#ffa052": d["negative"],
    "#ffe6d1": mix(d["negative"], "#ffffff", 0.72),
    "#7f5029": mix(d["negative"], "#000000", 0.5),
}


def gen_assets(d, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    cmap = ASSET_COLOR_MAP(d)
    for svg in ASSETS_SRC.glob("*.svg"):
        text = svg.read_text()
        for old, new in cmap.items():
            text = text.replace(old, new)
        (outdir / svg.name).write_text(text)


# ------------------------------------------------------------- devin --------

def ansi_colors(d):
    """16 ANSI colors: standard hues, saturation/value from the accent."""
    from generate import rgb2hsv, hsv2rgb
    _, s_acc, v_acc = rgb2hsv(hex2rgb(d["accent"]))
    s = max(0.45, min(s_acc, 0.9))
    v = max(0.55, min(v_acc, 0.9))

    def ansi(hue, sat=None, val=None):
        return hsv2rgb(hue, sat if sat is not None else s,
                       val if val is not None else v)

    bright = lambda c: mix(c, "#ffffff", 0.35)
    return {
        "black": "#000000",
        "red": d["negative"],
        "green": d["positive"],
        "yellow": ansi(0.16),
        "blue": ansi(0.60),
        "magenta": ansi(0.80),
        "cyan": ansi(0.50),
        "white": d["text"],
        "brightBlack": mix(d["background"], d["muted"], 0.5),
        "brightRed": bright(d["negative"]),
        "brightGreen": bright(d["positive"]),
        "brightYellow": bright(ansi(0.16)),
        "brightBlue": bright(ansi(0.60)),
        "brightMagenta": bright(ansi(0.80)),
        "brightCyan": bright(ansi(0.50)),
        "brightWhite": mix(d["background"], d["text"], 0.85),
    }


def devin_colors(d):
    bg, panel, entry = d["background"], d["panel"], d["entry"]
    text, muted, accent = d["text"], d["muted"], d["accent"]
    button, hover, neg, pos = d["button"], d["hover"], d["negative"], d["positive"]
    on_acc = d["on_accent"]
    sel_bg = mix(accent, bg, 0.80)
    term = ansi_colors(d)
    return {
        "focusBorder": accent,
        "foreground": text,
        "disabledForeground": muted,
        "errorForeground": neg,
        "descriptionForeground": muted,
        "icon.foreground": text,
        "sash.hoverBorder": accent,
        # workbench chrome
        "activityBar.background": entry,
        "activityBar.foreground": text,
        "activityBar.inactiveForeground": muted,
        "activityBar.border": d["border"],
        "activityBarBadge.background": accent,
        "activityBarBadge.foreground": on_acc,
        "sideBar.background": panel,
        "sideBar.foreground": text,
        "sideBar.border": d["border"],
        "sideBarTitle.foreground": text,
        "sideBarSectionHeader.background": entry,
        "titleBar.activeBackground": panel,
        "titleBar.activeForeground": text,
        "titleBar.inactiveBackground": d["title_inactive"],
        "titleBar.inactiveForeground": muted,
        "statusBar.background": panel,
        "statusBar.foreground": text,
        "statusBar.border": d["border"],
        "statusBar.noFolderBackground": entry,
        "statusBar.debuggingBackground": entry,
        "statusBarItem.hoverBackground": hover,
        "editorGroupHeader.tabsBackground": entry,
        "editorGroupHeader.tabsBorder": d["border"],
        "editorGroupHeader.tabActiveBackground": bg,
        "editorGroupHeader.tabActiveForeground": text,
        "editorGroupHeader.tabInactiveBackground": entry,
        "editorGroupHeader.tabInactiveForeground": muted,
        "editorGroup.border": d["border"],
        "tab.activeBackground": bg,
        "tab.activeForeground": text,
        "tab.inactiveBackground": entry,
        "tab.inactiveForeground": muted,
        "tab.border": d["border"],
        "tab.hoverBackground": hover,
        "editor.background": bg,
        "editor.foreground": text,
        "editorLineNumber.foreground": muted,
        "editorLineNumber.activeForeground": text,
        "editorCursor.foreground": accent,
        "editor.selectionBackground": sel_bg,
        "editor.inactiveSelectionBackground": mix(accent, bg, 0.88),
        "editor.lineHighlightBackground": mix(bg, panel, 0.4),
        "editor.lineHighlightBorder": mix(d["border"], bg, 0.5),
        "editor.findMatchBackground": mix(accent, bg, 0.6),
        "editor.findMatchHighlightBackground": mix(accent, bg, 0.8),
        "editor.wordHighlightBackground": mix(accent, bg, 0.85),
        "editorWidget.background": panel,
        "editorHoverWidget.background": panel,
        "editorSuggestWidget.background": panel,
        "editorSuggestWidget.border": d["border"],
        "editorSuggestWidget.selectedBackground": sel_bg,
        "editorSuggestWidget.highlightForeground": accent,
        "list.activeSelectionBackground": accent,
        "list.activeSelectionForeground": on_acc,
        "list.hoverBackground": hover,
        "list.focusBackground": sel_bg,
        "list.highlightForeground": accent,
        "list.inactiveSelectionBackground": sel_bg,
        "input.background": entry,
        "input.foreground": text,
        "input.border": d["border"],
        "inputOption.activeBorder": accent,
        "inputOption.hoverBackground": hover,
        "input.placeholderForeground": muted,
        "dropdown.background": panel,
        "dropdown.border": d["border"],
        "dropdown.listBackground": panel,
        "button.background": button,
        "button.foreground": text,
        "button.hoverBackground": hover,
        "button.border": d["border"],
        "button.secondaryBackground": entry,
        "button.secondaryForeground": text,
        "button.secondaryHoverBackground": hover,
        "checkbox.background": entry,
        "checkbox.border": d["border"],
        "checkbox.foreground": accent,
        "scrollbarSlider.background": mix(muted, bg, 0.4),
        "scrollbarSlider.hoverBackground": muted,
        "scrollbarSlider.activeBackground": accent,
        "minimap.background": bg,
        "panel.background": panel,
        "panel.border": d["border"],
        "panelTitle.activeForeground": text,
        "panelTitle.inactiveForeground": muted,
        "peekViewEditor.background": bg,
        "peekView.border": d["border"],
        "quickInput.background": panel,
        "quickInput.foreground": text,
        "menu.background": panel,
        "menu.foreground": text,
        "menu.selectionBackground": accent,
        "menu.selectionForeground": on_acc,
        "menu.separatorBackground": d["border"],
        "menubar.selectionBackground": accent,
        "menubar.selectionForeground": on_acc,
        "commandCenter.background": entry,
        "commandCenter.foreground": text,
        "commandCenter.border": d["border"],
        "terminal.background": entry,
        "terminal.foreground": text,
        "terminal.ansiBlack": term["black"],
        "terminal.ansiRed": term["red"],
        "terminal.ansiGreen": term["green"],
        "terminal.ansiYellow": term["yellow"],
        "terminal.ansiBlue": term["blue"],
        "terminal.ansiMagenta": term["magenta"],
        "terminal.ansiCyan": term["cyan"],
        "terminal.ansiWhite": term["white"],
        "terminal.ansiBrightBlack": term["brightBlack"],
        "terminal.ansiBrightRed": term["brightRed"],
        "terminal.ansiBrightGreen": term["brightGreen"],
        "terminal.ansiBrightYellow": term["brightYellow"],
        "terminal.ansiBrightBlue": term["brightBlue"],
        "terminal.ansiBrightMagenta": term["brightMagenta"],
        "terminal.ansiBrightCyan": term["brightCyan"],
        "terminal.ansiBrightWhite": term["brightWhite"],
        "terminalCursor.foreground": accent,
        "gitDecoration.addedResourceForeground": pos,
        "gitDecoration.modifiedResourceForeground": accent,
        "gitDecoration.deletedResourceForeground": neg,
        "gitDecoration.ignoredResourceForeground": muted,
        "gitDecoration.untrackedResourceForeground": pos,
        "gitDecoration.conflictingResourceForeground": neg,
        "editorError.foreground": neg,
        "editorWarning.foreground": neg,
        "editorInfo.foreground": accent,
        "editorHint.foreground": muted,
        "textLink.foreground": accent,
        "textLink.activeForeground": accent,
        "textBlockQuote.background": panel,
        "textBlockQuote.border": d["border"],
        "textCodeBlock.background": entry,
        "textPreformat.foreground": text,
        "textSeparator.foreground": d["border"],
        "badge.background": accent,
        "badge.foreground": on_acc,
        "progressBar.background": accent,
        "notifications.background": panel,
        "notifications.foreground": text,
        "notifications.border": d["border"],
        "notificationsErrorIcon.foreground": neg,
        "notificationsWarningIcon.foreground": neg,
        "notificationsInfoIcon.foreground": accent,
        "editorMarkerNavigation.background": panel,
        "editorMarkerNavigationError.background": neg,
        "editorMarkerNavigationWarning.background": neg,
        "diffEditor.insertedTextBackground": mix(pos, bg, 0.85),
        "diffEditor.removedTextBackground": mix(neg, bg, 0.85),
        "editorOverviewRuler.findMatchForeground": accent,
        "editorOverviewRuler.errorForeground": neg,
        "editorOverviewRuler.warningForeground": neg,
        "editorOverviewRuler.bracketMatchForeground": accent,
        "editorGutter.addedBackground": pos,
        "editorGutter.modifiedBackground": accent,
        "editorGutter.deletedBackground": neg,
        "editorBracketMatch.background": mix(accent, bg, 0.7),
        "editorBracketMatch.border": accent,
        "editorIndentGuide.background": mix(d["border"], bg, 0.5),
        "editorRuler.foreground": mix(d["border"], bg, 0.5),
        "editorWhitespace.foreground": mix(muted, bg, 0.5),
        "editorWidget.resizeBorder": accent,
        "settings.headerForeground": text,
        "settings.modifiedItemIndicator": accent,
        "welcomePage.background": bg,
        "welcomePage.progress.foreground": accent,
    }


# ------------------------------------------------------------- firefox ------

def firefox_css(d):
    bg, panel, entry = d["background"], d["panel"], d["entry"]
    border, text, muted = d["border"], d["text"], d["muted"]
    accent, button, hover = d["accent"], d["button"], d["hover"]
    on_acc = d["on_accent"]
    return f"""/* WOZT theme — generated from wozt-gtk-standard palette */
:root {{
  /* toolbar / tabs */
  --toolbar-bgcolor: {panel};
  --toolbar-color: {text};
  --toolbar-field-bgcolor: {entry};
  --toolbar-field-color: {text};
  --toolbar-field-border-color: {border};
  --toolbar-field-focus-bgcolor: {entry};
  --toolbar-field-focus-color: {text};
  --toolbar-field-focus-border-color: {accent};
  --toolbar-top-separator-color: {border};
  --toolbar-bottom-separator-color: {border};
  --toolbarbutton-icon-fill: {text};
  --toolbarbutton-icon-fill-attention: {accent};
  /* urlbar / popups / panels */
  --urlbar-view-bg-color: {panel};
  --urlbar-view-select-bgcolor: {accent};
  --urlbar-view-select-color: {on_acc};
  --urlbar-view-text-color: {text};
  --urlbar-text-color: {text};
  --panel-background-color: {panel};
  --panel-color: {text};
  --panel-border-color: {border};
  --panel-separator-color: {border};
  --popup-background-color: {panel};
  --popup-color: {text};
  --popup-border-color: {border};
  --arrowpanel-background: {panel};
  --arrowpanel-color: {text};
  --arrowpanel-border-color: {border};
  /* sidebar */
  --sidebar-bg-color: {panel};
  --sidebar-text-color: {text};
  --sidebar-border-color: {border};
  --sidebar-button-bgcolor-hover: {hover};
  /* in-content pages */
  --in-content-page-background: {bg};
  --in-content-page-color: {text};
  /* buttons */
  --button-bgcolor: {button};
  --button-color: {text};
  --button-hover-bgcolor: {hover};
  --button-border-color: {border};
  /* misc */
  --link-text-color: {accent};
  --text-color: {text};
  --caret-color: {accent};
  --focus-outline-color: {accent};
  --sidebar-search-color: {muted};
  --card-background-color: {entry};
  --card-border-color: {border};
  --infobar-button-text-color: {on_acc};
  --infobar-button-hover-text-color: {on_acc};
  --infobar-button-background-color: {accent};
  --infobar-button-hover-background-color: {hover};
  --infobar-button-border-color: {accent};
  --infobar-button-hover-border-color: {accent};
  --infobar-text-color: {text};
  --infobar-border-color: {border};
  --infobar-background-color: {panel};
  --infobar-icon-color: {accent};
  --tab-selected-bgcolor: {bg};
  --tab-selected-text-color: {text};
  --tab-line-color: {accent};
  --tab-hover-bgcolor: {hover};
  --tab-loading-fill: {accent};
  --tab-line-fill: {accent};
  --tab-card-background-color: {entry};
  --tab-card-color: {text};
  --tab-icon-fill: {text};
  --tab-icon-fill-attention: {accent};
  --tab-icon-fill-success: {d['positive']};
  --tab-selected-icon-fill: {text};
  --tab-selected-icon-fill-attention: {accent};
  --tab-selected-icon-fill-success: {d['positive']};
  --identity-popup-tab-color: {accent};
  --urlbar-unfocused-background-color: {entry};
  --urlbar-unfocused-color: {muted};
  --urlbar-unfocused-hover-background-color: {hover};
  --urlbar-unfocused-hover-color: {text};
  --urlbar-unfocused-selected-text-color: {text};
  --urlbar-unfocused-selected-bgcolor: {accent};
  --identity-popup-background: {panel};
  --identity-popup-color: {text};
  --identity-popup-border-color: {border};
}}

* {{
  scrollbar-color: {mix(muted, bg, 0.3)} {mix(bg, panel, 0.5)};
}}

::selection {{
  background-color: {accent};
  color: {on_acc};
}}

:-moz-ui-invalid {{
  box-shadow: 0 0 1.5px 1px {d['negative']};
}}

/* Direct rules — Firefox 153 ignores some :root vars for chrome surfaces */
#navigator-toolbox,
#TabsToolbar,
#PersonalToolbar,
#vertical-toolbar {{
  background: {panel} !important;
  color: {text} !important;
}}

#urlbar,
#urlbar-wrapper,
#urlbar-input-container,
.urlbar-input-box,
.urlbar-input,
.searchbar-textbox,
#searchbar,
#search-container,
moz-input-search {{
  background: {entry} !important;
  color: {text} !important;
  border-color: {border} !important;
}}

#urlbar .urlbar-input-box,
#urlbar-input-container {{
  background: {entry} !important;
}}

#nav-bar {{
  background: transparent !important;
}}

#urlbar[attention]:not([open]),
#urlbar[attention]:not([open]) > #urlbar-input-container {{
  border-color: {d['negative']} !important;
}}

.tab-background[selected="true"],
.tabbrowser-tab[selected="true"] .tab-background {{
  background: {bg} !important;
}}

.tab-text,
.tab-label {{
  color: {muted} !important;
}}

.tab-background[selected="true"] .tab-text,
.tabbrowser-tab[selected="true"] .tab-text {{
  color: {text} !important;
}}

#sidebar-box,
#sidebar-container,
sidebar {{
  background: {panel} !important;
  color: {text} !important;
  border-color: {border} !important;
}}

#sidebar-header,
#sidebar-header {{
  background: {entry} !important;
  color: {text} !important;
  border-color: {border} !important;
}}

.panel-arrowcontent,
#appMenu-popup,
panel[type="arrow"],
menupopup,
_moz-menupopup {{
  background-color: {panel} !important;
  color: {text} !important;
}}

menuitem,
menuitem > .menu-iconic-left,
menucaption {{
  color: {text} !important;
}}

menuitem[_moz-menuactive="true"],
menuitem:hover {{
  background-color: {accent} !important;
  color: {on_acc} !important;
}}

menuseparator {{
  border-top-color: {border} !important;
}}

#identity-popup,
#identity-popup-main-view,
#protections-popup-main-view,
#urlbar-view,
#urlbar-results {{
  background: {panel} !important;
  color: {text} !important;
}}

.urlbarView-row,
.urlbarView-row-2 {{
  color: {text} !important;
}}

.urlbarView-row[selected] {{
  background: {accent} !important;
  color: {on_acc} !important;
}}

.urlbarView-title,
.urlbarView-url,
.urlbarView-title-separator {{
  color: {text} !important;
}}

.urlbarView-url {{
  color: {muted} !important;
}}

#identity-popup-connection-view,
#permissions-prompt-popup,
#content-blocking-infobar,
#identity-popup-securityview-content {{
  background: {panel} !important;
  color: {text} !important;
}}

button,
button.panelButton,
.panelButton {{
  background: {button} !important;
  color: {text} !important;
  border-color: {border} !important;
}}

button:hover,
button.panelButton:hover,
.panelButton:hover {{
  background: {hover} !important;
}}
""" + '\n/* WOZT chrome surface fixes v1 */\n:root, panel, menupopup {\n  --panel-background: var(--toolbar-bgcolor) !important;\n  --panel-background-color: var(--toolbar-bgcolor) !important;\n  --panel-color: var(--toolbar-color) !important;\n  --panel-border-color: var(--toolbar-field-border-color) !important;\n  --panel-separator-color: var(--toolbar-field-border-color) !important;\n  --arrowpanel-background: var(--toolbar-bgcolor) !important;\n  --arrowpanel-color: var(--toolbar-color) !important;\n  --arrowpanel-border-color: var(--toolbar-field-border-color) !important;\n  --arrowpanel-dimmed: var(--button-hover-bgcolor) !important;\n  --arrowpanel-dimmed-further: var(--button-hover-bgcolor) !important;\n  --button-background-color: var(--button-bgcolor) !important;\n  --button-background-color-hover: var(--button-hover-bgcolor) !important;\n  --button-text-color: var(--toolbar-color) !important;\n  --button-border-color: var(--toolbar-field-border-color) !important;\n  --toolbarbutton-hover-background: var(--button-hover-bgcolor) !important;\n}\npanel::part(content), menupopup::part(content),\n.panel-arrowcontent, .panel-subview-body, panelview, .panel-viewstack,\n#appMenu-multiView, #appMenu-mainView, #downloadsPanel-mainView,\n#unified-extensions-view {\n  background-color: var(--toolbar-bgcolor) !important;\n  color: var(--toolbar-color) !important;\n  border-color: var(--toolbar-field-border-color) !important;\n}\n#urlbar-background, #searchbar {\n  background-color: var(--toolbar-field-bgcolor) !important;\n  border-color: var(--toolbar-field-border-color) !important;\n}\n#urlbar[focused] > #urlbar-background {\n  border-color: var(--toolbar-field-focus-border-color) !important;\n  outline-color: var(--toolbar-field-focus-border-color) !important;\n}\n#urlbar, #urlbar-wrapper, #urlbar-input-container,\n#urlbar .urlbar-input-box, #urlbar .urlbar-input {\n  background: transparent !important;\n}\n.urlbarView, .urlbarView-body-outer, .urlbarView-body-inner {\n  background-color: var(--toolbar-bgcolor) !important;\n  border-color: var(--toolbar-field-border-color) !important;\n  color: var(--toolbar-color) !important;\n}\n.urlbarView-row[selected], .urlbarView-row[selected] .urlbarView-row-inner {\n  background-color: var(--urlbar-view-select-bgcolor) !important;\n  color: var(--urlbar-view-select-color) !important;\n}\n.urlbarView-row[selected] :is(.urlbarView-title, .urlbarView-url, .urlbarView-title-separator, .urlbarView-action) {\n  color: var(--urlbar-view-select-color) !important;\n}\n.urlbarView-row:not([selected]):hover .urlbarView-row-inner,\n.subviewbutton:not([disabled]):hover {\n  background-color: var(--button-hover-bgcolor) !important;\n  color: var(--toolbar-color) !important;\n}\n.subviewbutton { color: var(--toolbar-color) !important; }\n.toolbarbutton-1, .toolbarbutton-1 > .toolbarbutton-icon {\n  fill: var(--toolbar-color) !important;\n}\n'


from wozt_integration import chrome, content, gtk, GTK_WIDGETS

def main():
    themes_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_THEMES
    OUT_GTK.mkdir(exist_ok=True)
    OUT_DEVIN.mkdir(exist_ok=True)
    OUT_FIREFOX.mkdir(exist_ok=True)
    for f in sorted(themes_dir.glob("*.json")):
        t = json.loads(f.read_text())
        pid, name = t["id"], t["name"]
        scheme = f"Wozt{name.replace(' ', '')}"
        d = derive(t["colors"])

        (OUT_GTK / f"{scheme}.colors.css").write_text(gtk(colors_css(d)))

        gen_assets(d, OUT_GTK / "assets" / scheme)

        devin = {"name": f"WOZT {name}", "type": "dark" if lum(hex2rgb(d["background"])) < 0.5 else "light",
                 "colors": devin_colors(d)}
        (OUT_DEVIN / f"{pid}.json").write_text(json.dumps(devin, indent=2) + "\n")

        chrome_css = chrome(firefox_css(d))
        (OUT_FIREFOX / f"{pid}.userChrome.css").write_text(chrome_css)
        (OUT_FIREFOX / f"{pid}.userContent.css").write_text(content(chrome_css))
        (OUT_GTK / "wozt-widgets.css").write_text(GTK_WIDGETS)
        print(f"gtk+devin+firefox: {pid} -> {scheme}")


if __name__ == "__main__":
    main()

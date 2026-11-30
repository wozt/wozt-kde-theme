#!/usr/bin/env python3
"""WOZT theme picker — GTK3 frontend for apply-all.sh.

Double-click a card to apply a palette everywhere (KDE, GTK, Devin, Firefox).
The first card "Default" restores Breeze Dark and removes WOZT overrides.
"""
import json
import subprocess
import sys
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, Pango, GLib

ROOT = Path(__file__).resolve().parent
THEMES_DIR = ROOT.parent / "wozt-gtk-standard" / "examples" / "themes"
APPLY = ROOT / "apply-all.sh"


def hx(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def load_themes():
    themes = []
    if THEMES_DIR.is_dir():
        for f in sorted(THEMES_DIR.glob("*.json")):
            t = json.loads(f.read_text())
            themes.append({"id": t["id"], "name": t["name"], "colors": t["colors"]})
    return themes


class Preview(Gtk.DrawingArea):
    """Mini mockup of an app window painted with the palette."""

    W, H = 220, 120

    def __init__(self, colors):
        super().__init__()
        self.colors = colors
        self.set_size_request(self.W, self.H)

    def do_draw(self, cr):
        w, h = self.get_allocated_width(), self.get_allocated_height()
        c = self.colors
        bg, panel = hx(c["background"]), hx(c["panel"])
        entry, border = hx(c["entry"]), hx(c["border"])
        text, muted = hx(c["text"]), hx(c["muted"])
        accent = hx(c["accent"])
        on_acc = (0.1, 0.1, 0.12) if sum(accent) / 3 > 0.6 else (1, 1, 1)
        button = hx(c["button"])

        # window
        cr.set_source_rgb(*bg)
        cr.rectangle(0, 0, w, h)
        cr.fill()
        # titlebar
        cr.set_source_rgb(*panel)
        cr.rectangle(0, 0, w, 20)
        cr.fill()
        cr.set_source_rgb(*border)
        cr.set_line_width(1)
        cr.move_to(0, 20)
        cr.line_to(w, 20)
        cr.stroke()
        # titlebar dots
        for i, col in enumerate(((0.9, 0.3, 0.3), (0.95, 0.75, 0.2), (0.3, 0.8, 0.4))):
            cr.set_source_rgb(*col)
            cr.arc(12 + i * 12, 10, 3.5, 0, 6.29)
            cr.fill()
        # sidebar
        cr.set_source_rgb(*entry)
        cr.rectangle(6, 28, 44, h - 40)
        cr.fill()
        cr.set_source_rgb(*border)
        cr.rectangle(6, 28, 44, h - 40)
        cr.stroke()
        # text lines in sidebar
        cr.set_source_rgb(*muted)
        for i, lw in enumerate((26, 20, 24)):
            cr.rectangle(11, 36 + i * 12, lw, 3)
            cr.fill()
        # content area: entry field
        cr.set_source_rgb(*entry)
        cr.rectangle(58, 30, w - 70, 18)
        cr.fill()
        cr.set_source_rgb(*border)
        cr.rectangle(58, 30, w - 70, 18)
        cr.stroke()
        cr.set_source_rgb(*muted)
        cr.rectangle(64, 36, 60, 3)
        cr.fill()
        # accent button
        cr.set_source_rgb(*accent)
        cr.rectangle(58, 56, 52, 18)
        cr.fill()
        cr.set_source_rgb(*on_acc)
        cr.rectangle(64, 62, 30, 3)
        cr.fill()
        # neutral button
        cr.set_source_rgb(*button)
        cr.rectangle(116, 56, 40, 18)
        cr.fill()
        cr.set_source_rgb(*text)
        cr.rectangle(122, 62, 24, 3)
        cr.fill()
        # more text lines
        cr.set_source_rgb(*muted)
        for i, lw in enumerate((w - 90, w - 110, w - 80)):
            cr.rectangle(58, 84 + i * 10, lw, 3)
            cr.fill()
        return False


DEFAULT_COLORS = {
    "background": "#1e1f22", "panel": "#2b2d31", "entry": "#252628",
    "border": "#3d4045", "text": "#f0f1f3", "muted": "#a0a3a8",
    "accent": "#3d9be9", "button": "#383a3f", "hover": "#45484e",
    "active": "#4a4d54", "negative": "#e57373",
}


class ThemeCard(Gtk.EventBox):
    def __init__(self, theme_id, name, colors, on_select, on_apply, is_default=False):
        super().__init__()
        self.theme_id = theme_id
        self.on_select = on_select
        self.on_apply = on_apply

        self.button = Gtk.Button()
        self.button.set_relief(Gtk.ReliefStyle.NONE)
        self.button.set_size_request(230, 165)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.button.add(box)

        self.preview = Preview(colors)
        box.pack_start(self.preview, False, False, 0)

        label = Gtk.Label()
        label.set_markup(f"<b>{name}</b>")
        label.set_ellipsize(Pango.EllipsizeMode.END)
        box.pack_start(label, False, False, 0)

        self.add(self.button)
        self.get_style_context().add_class("card")
        self.connect("button-press-event", self._on_press)

    def _on_press(self, _eb, ev):
        if ev.type == Gdk.EventType._2BUTTON_PRESS or ev.type == Gdk.EventType._3BUTTON_PRESS:
            self.on_apply(self.theme_id)
        else:
            self.on_select(self)
        return True


class ThemeWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="WOZT Themes")
        self.set_default_size(760, 480)
        self.set_border_width(10)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.add(root)

        header = Gtk.Label()
        header.set_markup("<span size='x-large'><b>WOZT Themes</b></span>\n"
                          "<span size='small'>Double-clic pour appliquer — "
                          "KDE, GTK, Devin et Firefox</span>")
        header.set_line_wrap(True)
        root.pack_start(header, False, False, 0)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_shadow_type(Gtk.ShadowType.NONE)
        root.pack_start(scroll, True, True, 0)

        self.flow = Gtk.FlowBox()
        self.flow.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.flow.set_max_children_per_line(4)
        self.flow.set_min_children_per_line(3)
        self.flow.set_column_spacing(10)
        self.flow.set_row_spacing(10)
        self.flow.set_margin_start(4)
        self.flow.set_margin_end(4)
        scroll.add(self.flow)

        # Default card first
        self._add_card("default", "Default (Breeze Dark)", DEFAULT_COLORS, True)
        for t in load_themes():
            self._add_card(t["id"], t["name"], t["colors"], False)

        self.status = Gtk.Label(label="Prêt.")
        self.status.set_halign(Gtk.Align.START)
        self.status.set_margin_top(6)
        root.pack_start(self.status, False, False, 0)

        css = Gtk.CssProvider()
        css.load_from_data(b"""
            .card { border: 1px solid alpha(#888,0.4); border-radius: 6px; }
            .card:selected { border: 2px solid #4a9eff; }
        """)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def _add_card(self, tid, name, colors, is_default):
        card = ThemeCard(tid, name, colors, self._select, self._apply, is_default)
        self.flow.add(card)
        card.show_all()
        return card

    def _select(self, card):
        self.flow.select_child(card)
        self.status.set_text(f"Sélectionné : {card.theme_id}")

    def _apply(self, tid):
        self.status.set_text(f"Application de {tid}…")
        self.get_window().set_cursor(Gdk.Cursor.new_for_display(
            Gdk.Display.get_default(), Gdk.CursorType.WATCH))

        def run():
            proc = subprocess.run(
                [str(APPLY), tid], capture_output=True, text=True, cwd=str(ROOT))
            out = (proc.stdout + proc.stderr).strip().splitlines()
            msg = out[-1] if out else ("OK" if proc.returncode == 0 else "Erreur")
            GLib.idle_add(self._done, tid, msg, proc.returncode)

        GLib.thread_new("apply", run)

    def _done(self, tid, msg, rc):
        self.get_window().set_cursor(None)
        prefix = "" if rc == 0 else "⚠ "
        self.status.set_text(f"{prefix}{tid}: {msg}")
        return False


def main():
    win = ThemeWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()

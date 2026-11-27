"""A tiny diagram DSL that renders to SVG.

Boxes hold HTML text (via foreignObject) so labels wrap on their own.
Arrows connect box edges, with optional curve and label.

    d = Diagram(1600, 900, title="The agent loop")
    d.box("llm", 600, 300, 400, 160, "LLM", kind="model", sub="decides what to do")
    d.arrow("user", "llm", "question")
    svg = d.svg()
"""
from __future__ import annotations

import html
import math

from .theme import FONT, INK, KINDS, MUTED, BG, LINE


class Diagram:
    def __init__(self, w: int = 1600, h: int = 900, title: str | None = None,
                 subtitle: str | None = None, bg: str = BG):
        self.w, self.h, self.title, self.subtitle, self.bg = w, h, title, subtitle, bg
        self.boxes: dict[str, tuple] = {}
        self.items: list[str] = []
        self.arrows: list[str] = []
        self.labels: list[str] = []

    # ------------------------------------------------------------------ boxes
    def box(self, id: str, x: float, y: float, w: float, h: float, label: str,
            kind: str = "plain", sub: str | None = None, icon: str | None = None,
            shape: str = "rect", size: int = 32, sub_size: int = 22, align: str = "center"):
        fill, stroke = KINDS[kind]
        text_color = "#ffffff" if kind == "accent" else INK
        sub_color = "#e6f3f1" if kind == "accent" else MUTED
        self.boxes[id] = (x, y, w, h, shape)
        if shape == "circle":
            r = min(w, h) / 2
            cx, cy = x + w / 2, y + h / 2
            self.items.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="4"/>')
        elif shape == "pill":
            self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{stroke}" stroke-width="4"/>')
        elif shape == "note":
            self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3" stroke-dasharray="10 7"/>')
        else:
            self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{fill}" stroke="{stroke}" stroke-width="4"/>')
        icon_html = f'<div style="font-size:{int(size*1.25)}px;line-height:1.1;margin-bottom:4px">{icon}</div>' if icon else ""
        sub_html = f'<div style="font-size:{sub_size}px;color:{sub_color};font-weight:400;margin-top:6px;line-height:1.3">{sub}</div>' if sub else ""
        justify = {"center": "center", "left": "flex-start"}[align]
        self.items.append(
            f'<foreignObject x="{x+10}" y="{y+6}" width="{w-20}" height="{h-12}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;display:flex;flex-direction:column;'
            f'justify-content:center;align-items:{justify};text-align:{align};font-family:{FONT};color:{text_color};'
            f'font-size:{size}px;font-weight:600;line-height:1.2">{icon_html}<div>{label}</div>{sub_html}</div></foreignObject>'
        )
        return self

    def text(self, x: float, y: float, w: float, h: float, content: str, size: int = 24,
             color: str = MUTED, weight: int = 400, align: str = "center"):
        self.labels.append(
            f'<foreignObject x="{x}" y="{y}" width="{w}" height="{h}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;display:flex;align-items:center;'
            f'justify-content:{"center" if align=="center" else "flex-start"};text-align:{align};font-family:{FONT};'
            f'font-size:{size}px;color:{color};font-weight:{weight};line-height:1.3"><div>{content}</div></div></foreignObject>'
        )
        return self

    def band(self, x: float, y: float, w: float, h: float, label: str | None = None,
             kind: str = "plain", dashed: bool = True):
        fill, stroke = KINDS[kind]
        dash = ' stroke-dasharray="12 8"' if dashed else ""
        self.items.insert(0, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="{fill}" fill-opacity="0.45" stroke="{stroke}" stroke-width="3"{dash}/>')
        if label:
            self.items.insert(1,
                f'<foreignObject x="{x+20}" y="{y+10}" width="{w-40}" height="44"><div xmlns="http://www.w3.org/1999/xhtml" '
                f'style="font-family:{FONT};font-size:24px;font-weight:700;color:{stroke};letter-spacing:0.04em;'
                f'text-transform:uppercase">{label}</div></foreignObject>')
        return self

    # ----------------------------------------------------------------- arrows
    def _anchor(self, id: str, toward: tuple[float, float]) -> tuple[float, float]:
        x, y, w, h, shape = self.boxes[id]
        cx, cy = x + w / 2, y + h / 2
        dx, dy = toward[0] - cx, toward[1] - cy
        if dx == 0 and dy == 0:
            return cx, cy
        if shape == "circle":
            r = min(w, h) / 2 + 4
            d = math.hypot(dx, dy)
            return cx + dx / d * r, cy + dy / d * r
        sx = (w / 2 + 6) / abs(dx) if dx else math.inf
        sy = (h / 2 + 6) / abs(dy) if dy else math.inf
        s = min(sx, sy)
        return cx + dx * s, cy + dy * s

    def _center(self, id):
        x, y, w, h, _ = self.boxes[id]
        return x + w / 2, y + h / 2

    def arrow(self, a: str, b: str, label: str | None = None, curve: float = 0,
              color: str = "#44515a", dashed: bool = False, width: int = 4,
              label_pos: float = 0.5, label_size: int = 24, both: bool = False,
              from_pt: tuple | None = None, to_pt: tuple | None = None):
        ca, cb = self._center(a), self._center(b)
        # Control point for a curved arrow: offset perpendicular to the line.
        mx, my = (ca[0] + cb[0]) / 2, (ca[1] + cb[1]) / 2
        dx, dy = cb[0] - ca[0], cb[1] - ca[1]
        L = math.hypot(dx, dy) or 1
        px, py = -dy / L, dx / L
        ctrl = (mx + px * curve, my + py * curve)
        p1 = from_pt or self._anchor(a, ctrl if curve else cb)
        p2 = to_pt or self._anchor(b, ctrl if curve else ca)
        dash = ' stroke-dasharray="12 9"' if dashed else ""
        mid = f'marker-end="url(#arrow-{color[1:]})"'
        start = f' marker-start="url(#arrowr-{color[1:]})"' if both else ""
        if curve:
            path = f'M{p1[0]:.1f},{p1[1]:.1f} Q{ctrl[0]:.1f},{ctrl[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}'
            t = label_pos
            lx = (1 - t) ** 2 * p1[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * p2[0]
            ly = (1 - t) ** 2 * p1[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * p2[1]
        else:
            path = f'M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f}'
            lx = p1[0] + (p2[0] - p1[0]) * label_pos
            ly = p1[1] + (p2[1] - p1[1]) * label_pos
        self._markers.add(color)
        self.arrows.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}"{dash} {mid}{start}/>')
        if label:
            wlab = max(80, min(420, int(len(_strip(label)) * label_size * 0.56) + 36))
            self.labels.append(
                f'<foreignObject x="{lx - wlab/2:.1f}" y="{ly - 24:.1f}" width="{wlab}" height="48">'
                f'<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;display:flex;align-items:center;justify-content:center">'
                f'<span style="background:#ffffff;border:2px solid {color};border-radius:999px;padding:3px 14px;'
                f'font-family:{FONT};font-size:{label_size}px;color:{INK};white-space:nowrap">{label}</span></div></foreignObject>')
        return self

    def line(self, x1: float, y1: float, x2: float, y2: float, label: str | None = None,
             color: str = "#44515a", dashed: bool = False, width: int = 4, head: bool = True,
             label_size: int = 22, label_dy: float = 0):
        dash = ' stroke-dasharray="12 9"' if dashed else ""
        mk = f' marker-end="url(#arrow-{color[1:]})"' if head else ""
        self._markers.add(color)
        self.arrows.append(f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" stroke="{color}" stroke-width="{width}"{dash}{mk}/>')
        if label:
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2 + label_dy
            wlab = max(80, min(560, int(len(_strip(label)) * label_size * 0.56) + 36))
            self.labels.append(
                f'<foreignObject x="{lx - wlab/2:.1f}" y="{ly - 24:.1f}" width="{wlab}" height="48">'
                f'<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;display:flex;align-items:center;justify-content:center">'
                f'<span style="background:#ffffff;border:2px solid {color};border-radius:999px;padding:3px 14px;'
                f'font-family:{FONT};font-size:{label_size}px;color:{INK};white-space:nowrap">{label}</span></div></foreignObject>')
        return self

    _markers: set = set()

    # ----------------------------------------------------------------- output
    def svg(self) -> str:
        top = 0
        head = []
        if self.title:
            head.append(f'<text x="60" y="78" font-family="{_attr(FONT)}" font-size="46" font-weight="700" fill="{INK}">{html.escape(self.title)}</text>')
            top = 1
        if self.subtitle:
            head.append(f'<text x="60" y="122" font-family="{_attr(FONT)}" font-size="26" fill="{MUTED}">{html.escape(self.subtitle)}</text>')
        markers = "".join(
            f'<marker id="arrow-{c[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            f'<marker id="arrowr-{c[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for c in sorted(self._markers | {"#44515a"}))
        body = "".join(self.items) + "".join(self.arrows) + "".join(self.labels)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'<defs>{markers}</defs><rect width="100%" height="100%" fill="{self.bg}"/>'
                f'{"".join(head)}{body}</svg>')

    def html(self) -> str:
        return f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;background:{self.bg}}}</style></head><body>{self.svg()}</body></html>'


def _strip(s: str) -> str:
    import re
    return re.sub(r"<[^>]+>", "", s)


def _attr(s: str) -> str:
    return html.escape(s, quote=True)

"""Small SVG composition kit used by the profile README generator."""
from __future__ import annotations

import base64
import html
import math
from pathlib import Path
from typing import Iterable, Sequence

SANS = "'Space Grotesk','Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace"
SERIF = "'Instrument Serif',Georgia,'Times New Roman',serif"

FONT_DIR = Path("assets/fonts")
FONT_FILES = [
    ("Space Grotesk", "SpaceGrotesk-Regular.woff2", 400),
    ("Space Grotesk", "SpaceGrotesk-SemiBold.woff2", 600),
    ("JetBrains Mono", "JetBrainsMono-Regular.woff2", 400),
    ("Instrument Serif", "InstrumentSerif-Regular.woff2", 400),
]


def _font_css() -> str:
    chunks = []
    for family, name, weight in FONT_FILES:
        path = FONT_DIR / name
        if not path.exists():
            raise FileNotFoundError(f"Missing font {path}; run scripts/subset_fonts.py")
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        chunks.append(
            "@font-face{font-family:'%s';font-style:normal;font-weight:%s;"
            "font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}"
            % (family, weight, b64)
        )
    return "\n".join(chunks)


FONT_CSS = _font_css()


def esc(value: object) -> str:
    return html.escape(str(value), quote=False)


def _extra(value: str) -> str:
    value = value.strip()
    return f" {value}" if value else ""


def fmt(value: int | float) -> str:
    return f"{int(value):,}"


def text(
    x: float,
    y: float,
    content: object,
    size: float = 16,
    fill: str = "#1B1711",
    font: str = "sans",
    weight: int = 400,
    anchor: str = "start",
    ls: float = 0,
    opacity: float = 1,
    extra: str = "",
) -> str:
    family = {"sans": SANS, "mono": MONO, "serif": SERIF}.get(font, SANS)
    spacing = f' letter-spacing="{ls}"' if ls else ""
    alpha = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"'
        f"{spacing}{alpha}{_extra(extra)}>{esc(content)}</text>"
    )


def rich_text(
    x: float,
    y: float,
    parts: Sequence[tuple[str, str]],
    size: float = 16,
    font: str = "sans",
    weight: int = 400,
    anchor: str = "start",
    ls: float = 0,
    extra: str = "",
) -> str:
    """parts is a sequence of (text, fill) pairs."""
    family = {"sans": SANS, "mono": MONO, "serif": SERIF}.get(font, SANS)
    spacing = f' letter-spacing="{ls}"' if ls else ""
    spans = "".join(
        f'<tspan fill="{color}">{esc(content)}</tspan>' for content, color in parts
    )
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="#1B1711" text-anchor="{anchor}"'
        f"{spacing}{_extra(extra)}>{spans}</text>"
    )


def rect(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str = "none",
    stroke: str = "none",
    rx: float = 0,
    opacity: float = 1,
    extra: str = "",
) -> str:
    alpha = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}"{alpha}{_extra(extra)}/>'
    )


def line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stroke: str = "#DED5C4",
    width: float = 1,
    opacity: float = 1,
    extra: str = "",
) -> str:
    alpha = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{stroke}" stroke-width="{width}"{alpha}{_extra(extra)}/>'
    )


def circle(
    cx: float,
    cy: float,
    r: float,
    fill: str = "none",
    stroke: str = "none",
    width: float = 1,
    opacity: float = 1,
    extra: str = "",
) -> str:
    alpha = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{width}"{alpha}{_extra(extra)}/>'
    )


def path(
    d: str,
    fill: str = "none",
    stroke: str = "none",
    width: float = 1,
    opacity: float = 1,
    extra: str = "",
) -> str:
    alpha = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<path d="{d}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{width}"{alpha}{_extra(extra)}/>'
    )


def icon(x: float, y: float, size: float, d: str, color: str, opacity: float = 1) -> str:
    scale = size / 24
    alpha = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<g transform="translate({x} {y}) scale({scale:.4f})"{alpha}>'
        f'<path d="{d}" fill="{color}"/></g>'
    )


STAR_PATH = "M12 2l2.9 6.26L22 9.27l-5 4.87L18.18 22 12 18.56 5.82 22 7 14.14l-5-4.87 7.1-1.01L12 2z"
ARROW_PATH = "M7 17L17 7M9 7h8v8"


def star(x: float, y: float, size: float, color: str, opacity: float = 1) -> str:
    return icon(x, y, size, STAR_PATH, color, opacity)


def arrow(x: float, y: float, size: float, color: str, opacity: float = 1) -> str:
    scale = size / 24
    alpha = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<g transform="translate({x} {y}) scale({scale:.4f})"{alpha}>'
        f'<path d="{ARROW_PATH}" fill="none" stroke="{color}" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round"/></g>'
    )


def diamond(x: float, y: float, size: float, color: str, opacity: float = 1) -> str:
    half = size / 2
    return path(
        f"M{x} {y - half}L{x + half} {y}L{x} {y + half}L{x - half} {y}Z",
        fill=color,
        opacity=opacity,
    )


def cross(x: float, y: float, size: float, color: str, opacity: float = 1) -> str:
    half = size / 2
    return (
        line(x - half, y, x + half, y, color, 1, opacity)
        + line(x, y - half, x, y + half, color, 1, opacity)
    )


def pill(
    x: float,
    y: float,
    label: str,
    color: str,
    size: float = 9,
    pad: float = 12,
    height: float = 24,
) -> str:
    width = len(label) * size * 0.61 + pad * 2
    return (
        rect(x, y, width, height, fill="none", stroke=color, rx=2, opacity=0.45)
        + text(
            x + width / 2,
            y + height / 2 + size * 0.36,
            label,
            size=size,
            fill=color,
            font="mono",
            anchor="middle",
            ls=0.5,
        )
    )


def pill_width(label: str, size: float = 9, pad: float = 12) -> float:
    return len(label) * size * 0.61 + pad * 2


def paragraph(
    x: float,
    y: float,
    lines: Iterable[str],
    size: float = 17,
    line_height: float = 27,
    fill: str = "#5B5344",
    weight: int = 400,
    ls: float = 0,
) -> str:
    return "".join(
        text(x, y + i * line_height, line, size, fill, weight=weight, ls=ls)
        for i, line in enumerate(lines)
    )


def waveform(
    x: float,
    y: float,
    w: float,
    h: float,
    values: Sequence[float],
    color: str,
    fill: str | None = None,
    width: float = 1.4,
    opacity: float = 1,
    extra: str = "",
) -> str:
    if len(values) < 2:
        return ""
    step = w / (len(values) - 1)
    points = []
    for i, v in enumerate(values):
        points.append((x + i * step, y + h - max(0.0, min(1.0, v)) * h))
    d = "M" + " L".join(f"{px:.2f} {py:.2f}" for px, py in points)
    out = ""
    if fill:
        out += path(d + f" L{x + w:.2f} {y + h:.2f} L{x:.2f} {y + h:.2f} Z", fill=fill)
    out += path(
        d,
        fill="none",
        stroke=color,
        width=width,
        opacity=opacity,
        extra=extra,
    )
    return out


def sparkline(
    x: float,
    y: float,
    w: float,
    h: float,
    values: Sequence[float],
    color: str,
    gradient_id: str,
) -> str:
    if len(values) < 2:
        return ""
    step = w / (len(values) - 1)
    pts = [(x + i * step, y + h - max(0.0, min(1.0, v)) * h) for i, v in enumerate(values)]
    d = "M" + " L".join(f"{px:.2f} {py:.2f}" for px, py in pts)
    area = d + f" L{x + w:.2f} {y + h:.2f} L{x:.2f} {y + h:.2f} Z"
    return (
        path(area, fill=f"url(#{gradient_id})")
        + path(d, fill="none", stroke=color, width=1.5, opacity=0.9)
    )


def heatmap(
    x: float,
    y: float,
    cell: float,
    gap: float,
    days: Sequence[tuple[str, int]],
    colors: Sequence[str],
    month_labels: bool = True,
    day_labels: bool = True,
    label_color: str = "#867B66",
    label_size: float = 9,
) -> str:
    """Render a 7 x N contribution grid. days must be ordered oldest -> newest."""
    out = []
    if not days:
        return ""
    # GitHub's graph starts weeks on Sunday. Pad the first week.
    weekday_index = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}
    first = days[0][0]
    from datetime import date

    y0, m0, d0 = map(int, first.split("-"))
    first_weekday = date(y0, m0, d0).weekday()  # Monday=0
    # We draw rows Monday..Sunday.
    pad = first_weekday
    padded: list[tuple[str, int] | None] = [None] * pad + list(days)
    weeks = math.ceil(len(padded) / 7)
    padded += [None] * (weeks * 7 - len(padded))

    # Month labels at the first column of each month.
    if month_labels:
        seen = set()
        for idx, item in enumerate(padded):
            if item is None:
                continue
            date_str, _ = item
            yy, mm, _dd = map(int, date_str.split("-"))
            if (yy, mm) not in seen:
                seen.add((yy, mm))
                col = idx // 7
                label = date(yy, mm, 1).strftime("%b").upper()
                out.append(
                    text(
                        x + col * (cell + gap),
                        y - 9,
                        label,
                        size=label_size,
                        fill=label_color,
                        font="mono",
                        ls=0.8,
                    )
                )
    if day_labels:
        for row, label in [(0, "MON"), (2, "WED"), (4, "FRI")]:
            out.append(
                text(
                    x - 10,
                    y + row * (cell + gap) + cell * 0.78,
                    label,
                    size=label_size,
                    fill=label_color,
                    font="mono",
                    anchor="end",
                    ls=0.5,
                )
            )

    for idx, item in enumerate(padded):
        col = idx // 7
        row = idx % 7
        cx = x + col * (cell + gap)
        cy = y + row * (cell + gap)
        if item is None:
            continue
        date_str, count = item
        level = 0
        if count > 0:
            # Contributions are heavily skewed; these thresholds keep the graph readable.
            if count >= 25:
                level = 4
            elif count >= 12:
                level = 3
            elif count >= 5:
                level = 2
            else:
                level = 1
        color = colors[min(level, len(colors) - 1)]
        out.append(
            f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="{max(1, cell * 0.18):.1f}" fill="{color}">'
            f"<title>{esc(date_str)} — {count} contribution{'s' if count != 1 else ''}</title></rect>"
        )
    return "".join(out)


def grid_defs(id_: str = "grid40", step: float = 40, opacity: float = 0.032) -> str:
    return (
        f'<pattern id="{id_}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<path d="M{step} 0H0V{step}" fill="none" stroke="#FFFFFF" stroke-opacity="{opacity}" stroke-width="1"/>'
        f"</pattern>"
    )


def dotgrid_defs(id_: str = "dotgrid", step: float = 18, opacity: float = 0.08) -> str:
    return (
        f'<pattern id="{id_}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<circle cx="1" cy="1" r="1" fill="#FFFFFF" fill-opacity="{opacity}"/>'
        f"</pattern>"
    )


def base_defs(extra: str = "") -> str:
    return extra


def svg_doc(
    width: int,
    height: int,
    title: str,
    desc: str,
    body: str,
    css: str = "",
    defs: str = "",
) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f"<title id=\"title\">{esc(title)}</title>\n"
        f"<desc id=\"desc\">{esc(desc)}</desc>\n"
        f"<defs><style>{FONT_CSS}\n{css}\n@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>{defs}</defs>\n"
        f"{body}\n</svg>\n"
    )

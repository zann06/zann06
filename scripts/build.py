"""Generate the self-contained SVG artwork for the zann06 profile README.

Design language: warm editorial — an ink-on-paper halftone portrait, serif
display type, mono micro-labels, hairline rules, and a single vermilion accent.
Every section ships as a desktop (1200px) and a mobile (640px) SVG so the
README reads well anywhere.

Privacy: this file is public. It intentionally contains no legal name, city,
coordinates, phone number, or email address. Only the public handle (Zoeeex),
the country, and public project links are used.
"""
from __future__ import annotations

import base64
import json
import math
import re
import sys
import textwrap
from datetime import date, datetime
from pathlib import Path
from typing import Sequence

from data import Profile, load, project, refresh
from privacy import find_leaks, has_private_denylist
from svgkit import (
    MONO,
    arrow,
    base_defs,
    circle,
    diamond,
    esc,
    fmt,
    heatmap,
    icon,
    line,
    paragraph,
    path,
    pill,
    pill_width,
    rect,
    rich_text,
    star,
    svg_doc,
    text,
    waveform,
)

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------

# Warm paper, ink type, one vermilion accent. No glow, no gradients, no
# secondary hues — hierarchy comes from scale, hairlines, and whitespace.
BG = "#F3EEE3"
PANEL = "#FAF6EE"
PANEL_2 = "#EAE3D3"
BORDER = "#DED5C4"
BORDER_2 = "#CBBFA9"
TEXT = "#1B1711"
MUTED = "#5B5344"
DIM = "#756B57"
FAINT = "#AA9E87"
ACCENT = "#B8401C"
ACCENT_SOFT = "#E1744B"
PAPER = BG
INK = TEXT

DISPLAY_NAME = "Zoeeex"
HANDLE = "zann06"
PORTRAIT = Path("assets/portrait-q64.png")
ICONS = json.loads(Path("assets/icons.json").read_text(encoding="utf-8"))

# Anything private is loaded from the git-ignored denylist or the CI secret;
# it is never written in this public source file. See scripts/privacy.py.

# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------

IDENTITY_ROWS = [
    ("STATUS", "Open to selected work", ACCENT),
    ("BUILDING", "AksesAI  ·  FormaAI", TEXT),
    ("EXPLORING", "On-chain governance", MUTED),
    ("LEARNING", "Agentic LLMs  ·  Solidity", DIM),
    ("OFFLINE", "Coffee  ·  badminton  ·  MLBB", FAINT),
]

TRACE = [
    ("2022", "FIRST COMMIT"),
    ("2024", "UX RESEARCH"),
    ("2025", "TERA ESPORTS"),
    ("2026", "AI × WEB3"),
]

TOOLS = [
    ("typescript", "TypeScript", "LANGUAGE", TEXT),
    ("react", "React", "INTERFACE", TEXT),
    ("nextdotjs", "Next.js", "FRAMEWORK", TEXT),
    ("tailwindcss", "Tailwind CSS", "STYLING", TEXT),
    ("threedotjs", "Three.js", "3D / WEBGL", TEXT),
    ("fastify", "Fastify", "BACKEND", TEXT),
    ("nodedotjs", "Node.js", "RUNTIME", TEXT),
    ("python", "Python", "AUTOMATION", TEXT),
    ("postgresql", "PostgreSQL", "DATABASE", TEXT),
    ("prisma", "Prisma", "ORM", TEXT),
    ("supabase", "Supabase", "BACKEND / DB", TEXT),
    ("solidity", "Solidity", "SMART CONTRACTS", TEXT),
    ("foundry", "Foundry", "EVM TOOLCHAIN", TEXT),
    ("figma", "Figma", "DESIGN", TEXT),
    ("flutter", "Flutter", "MOBILE", TEXT),
    ("git", "Git", "VERSION CONTROL", TEXT),
]

ART_KINDS = {"A": "directory", "S": "warehouse", "F": "document", "C": "ballot"}

FEATURED_META = [
    (
        "AksesAI",
        ACCENT,
        "A",
        "LIVE",
        "Community-verified directory of free AI APIs, models, and hosting — built for Indonesian builders.",
        ["AI DIRECTORY", "NEXT.JS 16", "SUPABASE"],
    ),
    (
        "StockSpace",
        ACCENT,
        "S",
        "LIVE",
        "Open-source inventory management with an explorable 3D warehouse. Bilingual ID / EN.",
        ["3D WAREHOUSE", "REACT THREE FIBER", "FASTIFY"],
    ),
    (
        "FormaAI",
        ACCENT,
        "F",
        "REPO",
        "Template-driven AI reports that refuse to invent facts. Your DOCX formatting, preserved.",
        ["EVIDENCE-FIRST", "DOCX", "SELF-HOSTED"],
    ),
    (
        "commons-mini-dao",
        ACCENT,
        "C",
        "REPO",
        "Local-first DAO governance: proposals, elections, and a treasury on a local Anvil chain.",
        ["SOLIDITY", "FOUNDRY", "GOVERNANCE"],
    ),
]

WORK_CLUSTERS = [
    (
        "AI SYSTEMS",
        TEXT,
        [
            ("MindMesh", "3D knowledge universe"),
            ("NetExpert", "Auditable expert system"),
            ("Enskripsi", "Block cipher lab"),
        ],
    ),
    (
        "WEB3 / ONCHAIN",
        TEXT,
        [
            ("PBOVERSE", "On-chain experiments"),
            ("Trade", "Market interface"),
            ("TugasBesarKriptografi", "Cryptography coursework"),
        ],
    ),
    (
        "3D / INTERACTIVE",
        TEXT,
        [
            ("TinyWorld", "Browser exploration"),
            ("Portofolio", "Three.js personal site"),
            ("arena-graphics", "Esports broadcast overlays"),
        ],
    ),
    (
        "PRODUCT / TOOLS",
        TEXT,
        [
            ("LMS", "RuangAjar for schools"),
            ("PixelOffice", "Pixel-art workspace"),
            ("GoMotion", "Ride-hailing simulator"),
        ],
    ),
]

LINKS = [
    ("GITHUB", "github.com/zann06", "https://github.com/zann06"),
    ("PORTFOLIO", "zann06.github.io/Portofolio", "https://zann06.github.io/Portofolio/"),
    ("REPOSITORIES", "github.com/zann06?tab=repositories", "https://github.com/zann06?tab=repositories"),
]

# One hue, five values — a printed contribution ramp rather than a UI heatmap.
HEAT = ["#E9E1D1", "#F0D2C2", "#E0A88C", "#C8704B", "#A8431F"]

# ---------------------------------------------------------------------------
# Motion
# ---------------------------------------------------------------------------

CSS = """
.pulse{animation:pulse 3.2s ease-in-out infinite;transform-origin:center;transform-box:fill-box}
.breathe{animation:breathe 7s ease-in-out infinite}
.marquee{animation:marquee var(--dur,40s) linear infinite;transform-box:fill-box}
.ring{animation:ring 4.2s ease-out infinite;transform-origin:center;transform-box:fill-box}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes breathe{0%,100%{opacity:.45}50%{opacity:1}}
@keyframes marquee{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@keyframes ring{0%{transform:scale(1);opacity:.9}70%{transform:scale(2.1);opacity:0}100%{transform:scale(2.1);opacity:0}}
"""

def svg(*args, **kwargs) -> str:
    kwargs.setdefault("css", CSS)
    kwargs.setdefault("defs", section_defs())
    return svg_doc(*args, **kwargs)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def portrait_b64() -> str:
    if not PORTRAIT.exists():
        raise FileNotFoundError(f"Missing {PORTRAIT}; run scripts/portrait.py")
    return base64.b64encode(PORTRAIT.read_bytes()).decode("ascii")


def background(w: int, h: int) -> str:
    return f'<rect width="{w}" height="{h}" fill="{BG}"/>'


def section_defs() -> str:
    return base_defs(
        '<linearGradient id="waveFill" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{ACCENT}" stop-opacity=".16"/>'
        f'<stop offset="100%" stop-color="{ACCENT}" stop-opacity="0"/>'
        "</linearGradient>"
    )


def section_bg(w: int, h: int) -> str:
    return background(w, h) + line(0, 0.5, w, 0.5, BORDER, 1, 0.9)


def panel(x: float, y: float, w: float, h: float, rx: float = 0) -> str:
    return rect(x, y, w, h, fill=PANEL, stroke=BORDER, rx=rx)


def top_bar(w: int, right: str, pad: int = 48) -> str:
    return (
        text(pad, 36, "ZOEEEX / PORTFOLIO", 9.5, ACCENT, "mono", ls=2.2)
        + text(w / 2, 36, "WEB3  /  AI  /  FULL-STACK", 9, DIM, "mono", anchor="middle", ls=1.4)
        + text(w - pad, 36, right, 9, FAINT, "mono", anchor="end", ls=1.0)
        + line(pad, 54, w - pad, 54, BORDER)
    )


def section_header(
    w: int,
    num: str,
    title: str,
    tagline: str,
    right: str,
    pad: float = 48,
    top: float = 64,
    rule: float = 190,
) -> str:
    return (
        text(pad, top, f"SECTION {num} / 05", 9, ACCENT, "mono", ls=2.2)
        + rect(pad, top + 8, 26, 1.6, fill=ACCENT, extra='class="breathe"')
        + text(pad, top + 62, title, 58, TEXT, "serif", ls=-0.8)
        + text(pad, top + 92, tagline, 15.5, MUTED)
        + text(w - pad, top, right, 9, FAINT, "mono", anchor="end", ls=1.4)
        + text(
            w - pad,
            top + 100,
            num,
            118,
            BORDER_2,
            "serif",
            anchor="end",
            opacity=0.55,
        )
        + line(pad, rule, w - pad, rule, BORDER)
        + rect(pad, rule - 0.7, 72, 1.4, fill=ACCENT)
    )


def section_header_m(
    w: int,
    num: str,
    title: str,
    tagline: str,
    top: float = 52,
    rule: float = 158,
) -> str:
    return (
        text(24, top, f"SECTION {num} / 05", 10, ACCENT, "mono", ls=2.0)
        + rect(24, top + 8, 22, 1.6, fill=ACCENT, extra='class="breathe"')
        + text(24, top + 52, title, 46, TEXT, "serif", ls=-0.6)
        + text(24, top + 78, tagline, 14, MUTED)
        + text(
            w - 24,
            top + 72,
            num,
            74,
            BORDER_2,
            "serif",
            anchor="end",
            opacity=0.55,
        )
        + line(24, rule, w - 24, rule, BORDER)
        + rect(24, rule - 0.7, 56, 1.4, fill=ACCENT)
    )


def section_footer(w: int, left: str, right: str, h: float, pad: float = 48, size: float = 8.5) -> str:
    return (
        line(pad, h - 56, w - pad, h - 56, BORDER)
        + text(pad, h - 30, left, size, DIM, "mono", ls=1.4)
        + text(w - pad, h - 30, right, size, MUTED, "mono", anchor="end", ls=1.4)
    )


def live_dot(x: float, y: float, color: str = ACCENT) -> str:
    return (
        circle(x, y, 5, fill=color, opacity=0.14)
        + circle(x, y, 2.4, fill=color, extra='class="pulse"')
    )


def marquee(x: float, y: float, w: float, content: str, size: float = 8.5, color: str = FAINT, dur: float = 34) -> str:
    """A seamless ticker.

    The text is written twice and the whole run slides by exactly half of its
    own bounding box (`transform-box: fill-box`), so the loop is seamless no
    matter which font actually renders it.
    """
    clip_id = f"mq{int(x)}x{int(y)}"
    return (
        f'<clipPath id="{clip_id}"><rect x="{x}" y="{y - size * 1.5:.1f}" width="{w}" height="{size * 2.8:.1f}"/></clipPath>'
        f'<g clip-path="url(#{clip_id})">'
        f'<text class="marquee" style="--dur:{dur}s" x="{x}" y="{y}" font-family="{MONO}" '
        f'font-size="{size}" fill="{color}" letter-spacing="1.8">{esc(content + content)}</text>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# Portrait module
# ---------------------------------------------------------------------------


def portrait_module(profile: Profile, x: float, y: float, w: float, h: float, footer: float) -> str:
    """A plain, letterpress-style portrait plate with a data footer."""
    img_h = h - footer
    b64 = portrait_b64()
    clip_id = f"pclip{int(x)}x{int(y)}"
    out = [
        f'<clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{w}" height="{img_h}"/></clipPath>',
        rect(x, y, w, h, fill=PANEL, stroke=BORDER),
        rect(x + 1, y + 1, w - 2, img_h - 1, fill=PANEL_2),
        f'<image href="data:image/png;base64,{b64}" x="{x}" y="{y}" width="{w}" height="{img_h}" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{clip_id})"/>',
        rect(x, y, w, img_h, fill="none", stroke=BORDER),
        line(x, y + img_h, x + w, y + img_h, BORDER),
        text(x + 20, y + img_h + 27, "PORTRAIT / 2026", 8.5, DIM, "mono", ls=1.4),
        text(x + w - 20, y + img_h + 27, "ID / 05", 8.5, ACCENT, "mono", anchor="end", ls=1.2),
    ]
    out.append(
        waveform(
            x + 158,
            y + img_h + 15,
            96,
            13,
            profile.recent_values[-14:],
            ACCENT,
            fill="url(#waveFill)",
            width=1.1,
            opacity=0.55,
        )
    )
    return "".join(out)


# ---------------------------------------------------------------------------
# 00 / Hero
# ---------------------------------------------------------------------------


def hero(profile: Profile) -> str:
    w, h = 1200, 740
    out = [background(w, h)]
    out.append(portrait_module(profile, 772, 88, 380, 540, 44))
    out.append(top_bar(w, f"UPDATED {profile.updated_label}"))
    out.append(line(748, 96, 748, 604, BORDER, 1, 0.7))
    out.append(text(48, 140, "INDONESIA / WEB3 / AI / FULL-STACK", 10, ACCENT, "mono", ls=2.6))
    out.append(
        rich_text(44, 266, [("Zoeeex", TEXT), (".", ACCENT)], 136, "serif", ls=-2.4, weight=400)
    )
    out.append(
        rich_text(
            48,
            318,
            [
                ("Web3", TEXT),
                ("  /  ", FAINT),
                ("AI Automation", TEXT),
                ("  /  ", FAINT),
                ("Full-stack", TEXT),
            ],
            20,
            weight=400,
        )
    )
    out.append(text(48, 352, "INDONESIA · GMT+7 · REMOTE-FRIENDLY", 9.5, DIM, "mono", ls=1.4))
    out.append(
        paragraph(
            48,
            400,
            [
                "I build at the intersection of Web3, AI, and the web —",
                "local-first systems, autonomous agents, and products that ship.",
            ],
            17,
            27,
            MUTED,
        )
    )
    out.append(circle(52, 462, 3.2, fill=ACCENT, extra='class="pulse"'))
    out.append(text(62, 466, "OPEN TO SELECTED WORK", 9, ACCENT, "mono", ls=1.5))
    out.append(line(252, 451, 252, 471, BORDER_2))
    out.append(text(272, 466, "HEAD OF TECH @ TERA ESPORTS", 9, DIM, "mono", ls=1.2))
    # Stats.
    out.append(line(48, 512, 720, 512, BORDER))
    stats = [
        (fmt(profile.repo_count), "PUBLIC REPOS"),
        (fmt(profile.stars), "STARS EARNED"),
        (fmt(profile.total_contributions), "CONTRIBUTIONS"),
        (fmt(profile.followers), "FOLLOWERS"),
    ]
    for i, (value, label) in enumerate(stats):
        x = 48 + i * 168
        if i:
            out.append(line(x - 12, 530, x - 12, 598, BORDER))
        out.append(text(x, 578, value, 44, TEXT, "serif", ls=-0.6))
        out.append(text(x, 600, label, 9, DIM, "mono", ls=1.5))
    # Footer rule and ticker.
    out.append(line(48, 640, 1152, 640, BORDER))
    out.append(text(48, 668, "INDEX 001 / PROFILE", 8.5, DIM, "mono", ls=1.5))
    out.append(text(1152, 668, "SCROLL FOR MORE  →", 8.5, MUTED, "mono", anchor="end", ls=1.5))
    out.append(
        marquee(
            48,
            712,
            1104,
            "WEB3  ·  AI AUTOMATION  ·  FULL-STACK  ·  UX RESEARCH  ·  ESPORTS  ·  LOCAL-FIRST  ·  OPEN SOURCE  ·  ",
            size=8.5,
            dur=50,
        )
    )
    return svg(
        w,
        h,
        f"{DISPLAY_NAME} — Web3, AI automation, and full-stack development",
        "Warm editorial profile hero with an ink halftone portrait, live GitHub statistics, and links to Zoeeex's work.",
        "".join(out),
    )


def hero_mobile(profile: Profile) -> str:
    w, h = 640, 1150
    out = [background(w, h)]
    out.append(portrait_module(profile, 140, 84, 360, 520, 42))
    out.append(top_bar(w, f"UPDATED {profile.updated_label}", pad=32))
    out.append(text(32, 656, "INDONESIA / WEB3 / AI / FULL-STACK", 11.5, ACCENT, "mono", ls=2.2))
    out.append(
        rich_text(28, 736, [("Zoeeex", TEXT), (".", ACCENT)], 96, "serif", ls=-2.4, weight=400)
    )
    out.append(
        rich_text(
            32,
            780,
            [
                ("Web3", TEXT),
                ("  /  ", FAINT),
                ("AI Automation", TEXT),
                ("  /  ", FAINT),
                ("Full-stack", TEXT),
            ],
            18,
            weight=400,
        )
    )
    out.append(text(32, 812, "INDONESIA · GMT+7 · REMOTE-FRIENDLY", 11, DIM, "mono", ls=1.0))
    out.append(
        paragraph(
            32,
            854,
            [
                "I build at the intersection of Web3, AI, and the web —",
                "local-first systems, autonomous agents, and products that ship.",
            ],
            17.5,
            26,
            MUTED,
        )
    )
    out.append(circle(36, 918, 3.5, fill=ACCENT, extra='class="pulse"'))
    out.append(text(48, 923, "OPEN TO SELECTED WORK", 12.5, ACCENT, "mono", ls=1.3))
    out.append(text(32, 952, "HEAD OF TECH @ TERA ESPORTS", 12, DIM, "mono", ls=1.1))
    # Stats in one readable row.
    out.append(line(32, 982, 608, 982, BORDER))
    stats = [
        (fmt(profile.repo_count), "REPOS"),
        (fmt(profile.stars), "STARS"),
        (fmt(profile.total_contributions), "CONTRIBS"),
        (fmt(profile.followers), "FOLLOWERS"),
    ]
    for i, (value, label) in enumerate(stats):
        x = 32 + i * 148
        if i:
            out.append(line(x - 12, 996, x - 12, 1046, BORDER))
        out.append(text(x, 1034, value, 34, TEXT, "serif", ls=-0.4))
        out.append(text(x, 1052, label, 8.5, DIM, "mono", ls=1.0))
    out.append(line(32, 1070, 608, 1070, BORDER))
    out.append(text(32, 1096, "INDEX 001 / PROFILE", 9, DIM, "mono", ls=1.4))
    out.append(text(608, 1096, "SCROLL  →", 9, MUTED, "mono", anchor="end", ls=1.4))
    out.append(
        marquee(
            32,
            1128,
            576,
            "WEB3  ·  AI AUTOMATION  ·  FULL-STACK  ·  UX RESEARCH  ·  ESPORTS  ·  ",
            size=9,
            dur=38,
        )
    )
    return svg(
        w,
        h,
        f"{DISPLAY_NAME} — mobile profile hero",
        "Mobile version of the warm editorial profile hero with an ink halftone portrait and live GitHub statistics.",
        "".join(out),
    )


# ---------------------------------------------------------------------------
# 01 / Identity
# ---------------------------------------------------------------------------


def identity(profile: Profile) -> str:
    w, h = 1200, 700
    out = [
        section_bg(w, h),
        section_header(w, "01", "Identity", "The human behind the work.", "PROFILE / ORIGIN"),
    ]
    x, y, pw, ph = 48, 214, 700, 394
    out.append(panel(x, y, pw, ph))
    out.append(text(x + 32, y + 28, "PROFILE / 001", 8.5, ACCENT, "mono", ls=1.5))
    out.append(text(x + pw - 32, y + 28, "VERIFIED HUMAN", 8, DIM, "mono", anchor="end", ls=1.2))
    out.append(rect(x + 32, y + 54, 42, 2, fill=ACCENT))
    out.append(text(x + 32, y + 102, "Curious by default.", 42, TEXT, "serif", ls=-0.6))
    out.append(text(x + 32, y + 148, "Builder by obsession.", 42, ACCENT, "serif", ls=-0.6))
    out.append(
        paragraph(
            x + 32,
            y + 188,
            [
                "Informatics student in Indonesia, esports tech lead, and a full-stack",
                "builder who cares about the space between people and systems. I ship",
                "local-first tools, AI that cites its sources, and interfaces that feel",
                "obvious on the first try.",
            ],
            15.5,
            25,
            MUTED,
        )
    )
    out.append(line(x + 32, y + 286, x + pw - 32, y + 286, BORDER))
    facts = [
        ("BASED IN", "Indonesia (GMT+7)"),
        ("DISCIPLINE", "Full-stack + UX research"),
        ("CURRENTLY", "Head of Tech @ TERA Esports"),
    ]
    for i, (label, value) in enumerate(facts):
        fx = x + 32 + i * 214
        out.append(text(fx, y + 316, label, 8.5, DIM, "mono", ls=1.4))
        out.append(text(fx, y + 340, value, 13.5, TEXT, weight=600))
    out.append(
        waveform(
            x + 32,
            y + 352,
            118,
            22,
            profile.weekly_values[-18:],
            ACCENT,
            fill="url(#waveFill)",
            width=1.2,
            opacity=0.65,
        )
    )
    out.append(text(x + 166, y + 372, "CONSISTENCY OVER INTENSITY", 8.5, DIM, "mono", ls=1.3))
    out.append(text(x + pw - 32, y + 372, "SINCE 2022", 8.5, FAINT, "mono", anchor="end", ls=1.3))

    rx, rw = 772, 380
    out.append(panel(rx, y, rw, ph))
    out.append(live_dot(rx + 28, y + 30))
    out.append(text(rx + 40, y + 34, "SIGNAL SNAPSHOT", 9, ACCENT, "mono", ls=1.4))
    out.append(text(rx + rw - 28, y + 34, "CURATED 2026", 8, DIM, "mono", anchor="end", ls=1.1))
    out.append(line(rx + 28, y + 50, rx + rw - 28, y + 50, BORDER))
    for i, (label, value, color) in enumerate(IDENTITY_ROWS):
        ry = y + 78 + i * 44
        out.append(text(rx + 28, ry, label, 8, DIM, "mono", ls=1.5))
        out.append(text(rx + 28, ry + 18, value, 12.5, TEXT))
        out.append(circle(rx + rw - 30, ry + 6, 2.2, fill=color))
        out.append(line(rx + 28, ry + 29, rx + rw - 28, ry + 29, BORDER, 1, 0.7))
    out.append(text(rx + 28, y + 312, "CAREER TRACE", 8.5, ACCENT, "mono", ls=1.5))
    out.append(line(rx + 30, y + 334, rx + rw - 30, y + 334, BORDER_2))
    positions = [rx + 36, rx + 142, rx + 248, rx + rw - 36]
    for i, ((year, label), tx) in enumerate(zip(TRACE, positions)):
        anchor = "start" if i == 0 else "end" if i == len(TRACE) - 1 else "middle"
        if i == len(TRACE) - 1:
            out.append(circle(tx, y + 334, 3.6, fill=ACCENT))
            out.append(circle(tx, y + 334, 7.2, fill="none", stroke=ACCENT, width=1, opacity=0.35))
        else:
            out.append(circle(tx, y + 334, 3.2, fill=PANEL, stroke=MUTED, width=1))
        out.append(text(tx, y + 356, year, 9, TEXT, "mono", anchor=anchor, ls=0.8))
        out.append(text(tx, y + 372, label, 7.5, DIM, "mono", anchor=anchor, ls=0.7))
    out.append(section_footer(w, "01 / IDENTITY", "NEXT / TOOLKIT  →", h))
    return svg(
        w,
        h,
        "01 Identity — Zoeeex",
        "Profile section describing Zoeeex: informatics student in Indonesia, esports tech lead, full-stack builder, and current focus.",
        "".join(out),
    )


def identity_mobile(profile: Profile) -> str:
    w, h = 640, 1120
    out = [
        section_bg(w, h),
        section_header_m(w, "01", "Identity", "The human behind the work."),
    ]
    x, y, pw, ph = 24, 180, 592, 448
    out.append(panel(x, y, pw, ph))
    out.append(text(x + 24, y + 26, "PROFILE / 001", 9, ACCENT, "mono", ls=1.4))
    out.append(text(x + pw - 24, y + 26, "VERIFIED HUMAN", 8.5, DIM, "mono", anchor="end", ls=1.0))
    out.append(rect(x + 24, y + 50, 36, 2, fill=ACCENT))
    out.append(text(x + 24, y + 88, "Curious by default.", 31, TEXT, "serif", ls=-0.4))
    out.append(text(x + 24, y + 124, "Builder by obsession.", 31, ACCENT, "serif", ls=-0.4))
    out.append(
        paragraph(
            x + 24,
            y + 162,
            [
                "Informatics student in Indonesia, esports tech lead, and a",
                "full-stack builder who cares about the space between people",
                "and systems. I ship local-first tools, AI that cites its",
                "sources, and interfaces that feel obvious on the first try.",
            ],
            17,
            24,
            MUTED,
        )
    )
    out.append(line(x + 24, y + 262, x + pw - 24, y + 262, BORDER))
    facts = [
        ("BASED IN", "Indonesia (GMT+7)"),
        ("DISCIPLINE", "Full-stack + UX research"),
        ("CURRENTLY", "Head of Tech @ TERA Esports"),
    ]
    for i, (label, value) in enumerate(facts):
        fy = y + 292 + i * 42
        out.append(text(x + 24, fy, label, 9.5, DIM, "mono", ls=1.3))
        out.append(text(x + 24, fy + 20, value, 15, TEXT, weight=600))
    # Footer of the card: a small live meter plus a caption.
    out.append(line(x + 24, y + 408, x + pw - 24, y + 408, BORDER, 1, 0.8))
    out.append(
        waveform(
            x + 24,
            y + 410,
            104,
            20,
            profile.weekly_values[-16:],
            ACCENT,
            fill="url(#waveFill)",
            width=1.2,
            opacity=0.62,
        )
    )
    out.append(text(x + pw - 24, y + 428, "CONSISTENCY OVER INTENSITY", 8.5, DIM, "mono", anchor="end", ls=1.1))

    ry, rh = 646, 390
    out.append(panel(x, ry, pw, rh))
    out.append(live_dot(x + 28, ry + 30))
    out.append(text(x + 40, ry + 34, "SIGNAL SNAPSHOT", 10.5, ACCENT, "mono", ls=1.4))
    out.append(text(x + pw - 28, ry + 34, "CURATED 2026", 8.5, DIM, "mono", anchor="end", ls=1.0))
    out.append(line(x + 28, ry + 50, x + pw - 28, ry + 50, BORDER))
    for i, (label, value, color) in enumerate(IDENTITY_ROWS):
        iy = ry + 78 + i * 44
        out.append(text(x + 28, iy, label, 9.5, DIM, "mono", ls=1.4))
        out.append(text(x + 28, iy + 18, value, 14.5, TEXT))
        out.append(circle(x + pw - 30, iy + 6, 2.4, fill=color))
        out.append(line(x + 28, iy + 29, x + pw - 28, iy + 29, BORDER, 1, 0.7))
    out.append(text(x + 28, ry + 310, "CAREER TRACE", 9.5, ACCENT, "mono", ls=1.4))
    out.append(line(x + 30, ry + 330, x + pw - 30, ry + 330, BORDER_2))
    positions = [x + 34, x + 200, x + 366, x + pw - 34]
    for i, ((year, label), tx) in enumerate(zip(TRACE, positions)):
        anchor = "start" if i == 0 else "end" if i == len(TRACE) - 1 else "middle"
        if i == len(TRACE) - 1:
            out.append(circle(tx, ry + 330, 3.6, fill=ACCENT))
            out.append(circle(tx, ry + 330, 7.2, fill="none", stroke=ACCENT, width=1, opacity=0.35))
        else:
            out.append(circle(tx, ry + 330, 3.2, fill=PANEL, stroke=MUTED, width=1))
        out.append(text(tx, ry + 354, year, 10.5, TEXT, "mono", anchor=anchor, ls=0.6))
        out.append(text(tx, ry + 370, label, 8.5, DIM, "mono", anchor=anchor, ls=0.4))
    out.append(section_footer(w, "01 / IDENTITY", "NEXT / TOOLKIT  →", h, pad=24, size=9.5))
    return svg(
        w,
        h,
        "01 Identity — Zoeeex (mobile)",
        "Mobile identity section describing Zoeeex, background, current focus, and career trace.",
        "".join(out),
    )


# ---------------------------------------------------------------------------
# 02 / Toolkit
# ---------------------------------------------------------------------------


def foundry_mark(x: float, y: float, size: float, color: str) -> str:
    cx, cy = x + size / 2, y + size / 2
    r = size * 0.48
    pts = []
    for angle in range(-90, 270, 60):
        rad = math.radians(angle)
        pts.append(f"{cx + math.cos(rad) * r:.2f} {cy + math.sin(rad) * r:.2f}")
    return path("M" + " L".join(pts) + " Z", stroke=color, width=1.4, opacity=0.9) + text(
        cx, cy + size * 0.19, "F", size * 0.58, color, "mono", anchor="middle", weight=600
    )


def tool_tile(
    x: float,
    y: float,
    w: float,
    h: float,
    index: int,
    key: str,
    name: str,
    category: str,
    color: str,
    small: bool = False,
) -> str:
    out = [
        rect(x, y, w, h, fill=PANEL, stroke=BORDER),
    ]
    if key == "foundry":
        out.append(foundry_mark(x + (16 if small else 20), y + (18 if small else 22), 24 if small else 28, color))
    else:
        out.append(icon(x + (16 if small else 20), y + (18 if small else 22), 24 if small else 28, ICONS[key]["path"], color))
    name_x = x + (48 if small else 62)
    out.append(text(name_x, y + (38 if small else 43), name, 14.5 if small else 15.5, TEXT, weight=600, ls=-0.2))
    out.append(text(name_x, y + (58 if small else 65), category, 8.5 if small else 9, DIM, "mono", ls=1.1))
    out.append(text(x + w - (14 if small else 18), y + (24 if small else 28), f"{index:02d}", 7.5, FAINT, "mono", anchor="end", ls=0.8))
    return "".join(out)


def toolkit(profile: Profile) -> str:
    w, h = 1200, 780
    out = [
        section_bg(w, h),
        section_header(w, "02", "Toolkit", "The instruments behind the work.", "STACK / 16 TOOLS"),
    ]
    for i, (key, name, category, color) in enumerate(TOOLS):
        col, row = i % 4, i // 4
        out.append(
            tool_tile(48 + col * 280, 214 + row * 114, 264, 100, i + 1, key, name, category, color)
        )
    out.append(text(48, 692, "ALSO IN THE BAG", 9, ACCENT, "mono", ls=1.4))
    out.append(
        text(
            196,
            692,
            "PLAYWRIGHT  ·  STREAMLIT  ·  OBS STUDIO  ·  VERCEL  ·  FRAMER MOTION  ·  NOTION",
            9,
            MUTED,
            "mono",
            ls=0.8,
        )
    )
    out.append(text(1152, 692, "LOCAL-FIRST / OPEN SOURCE", 9, FAINT, "mono", anchor="end", ls=1.2))
    out.append(section_footer(w, "02 / TOOLKIT", "NEXT / SELECTED WORK  →", h))
    return svg(
        w,
        h,
        "02 Toolkit — languages, frameworks, and tools",
        "Zoeeex's toolkit: TypeScript, React, Next.js, Tailwind CSS, Three.js, Fastify, Node.js, Python, PostgreSQL, Prisma, Supabase, Solidity, Foundry, Figma, Flutter, and Git.",
        "".join(out),
    )


def toolkit_mobile(profile: Profile) -> str:
    w, h = 640, 1080
    out = [
        section_bg(w, h),
        section_header_m(w, "02", "Toolkit", "The instruments behind the work."),
    ]
    for i, (key, name, category, color) in enumerate(TOOLS):
        col, row = i % 2, i // 2
        out.append(
            tool_tile(24 + col * 304, 180 + row * 98, 288, 86, i + 1, key, name, category, color, small=True)
        )
    out.append(text(24, 980, "ALSO IN THE BAG", 9.5, ACCENT, "mono", ls=1.4))
    out.append(
        text(
            24,
            1000,
            "PLAYWRIGHT  ·  STREAMLIT  ·  OBS  ·  VERCEL  ·  FRAMER MOTION  ·  NOTION",
            9.5,
            MUTED,
            "mono",
            ls=0.6,
        )
    )
    out.append(section_footer(w, "02 / TOOLKIT", "NEXT / WORK  →", h, pad=24, size=9.5))
    return svg(
        w,
        h,
        "02 Toolkit — Zoeeex's stack (mobile)",
        "Mobile toolkit section listing the languages, frameworks, databases, and tools Zoeeex uses to build products.",
        "".join(out),
    )


# ---------------------------------------------------------------------------
# 03 / Selected work
# ---------------------------------------------------------------------------


def mock_art(kind: str, x: float, y: float, w: float, h: float, color: str) -> str:
    """A tiny abstract UI vignette that hints at each project, no screenshots."""
    out = [rect(x, y, w, h, fill=PANEL_2, stroke=BORDER)]
    ix, iy, iw, ih = x + 12, y + 12, w - 24, h - 24
    if kind == "directory":
        # Search field.
        out.append(rect(ix, iy, iw, 14, fill=PANEL, stroke=BORDER, rx=7))
        out.append(circle(ix + 8, iy + 7, 2.6, stroke=DIM, width=1))
        out.append(rect(ix + 16, iy + 6, iw * 0.42, 2, fill=FAINT, rx=1, opacity=0.8))
        for i in range(3):
            ry = iy + 22 + i * 17
            out.append(
                rect(
                    ix,
                    ry,
                    iw,
                    13,
                    fill="#F5DFD4" if i == 0 else PANEL,
                    stroke=color if i == 0 else BORDER,
                    rx=2,
                    opacity=1 if i == 0 else 0.9,
                )
            )
            out.append(rect(ix + 4, ry + 4, 5, 5, fill=color if i == 0 else FAINT, rx=1, opacity=0.9 if i == 0 else 0.5))
            out.append(rect(ix + 13, ry + 4.5, iw * (0.4 - i * 0.06), 2, fill=TEXT if i == 0 else FAINT, rx=1, opacity=0.8 if i == 0 else 0.5))
            out.append(rect(ix + 13, ry + 8.5, iw * 0.22, 1.6, fill=FAINT, rx=0.8, opacity=0.4))
    elif kind == "warehouse":
        # Isometric crates on a floor grid.
        out.append(line(ix, iy + ih - 12, ix + iw, iy + ih - 12, BORDER_2, 1, 0.9))
        for gx in range(1, 4):
            out.append(line(ix + gx * iw / 4, iy + 18, ix + gx * iw / 4, iy + ih - 12, BORDER, 1, 0.5))
        boxes = [(0.30, 0.52, 0.9), (0.58, 0.42, 1.0), (0.44, 0.28, 0.72)]
        for fx, fy, scale in boxes:
            cx = ix + iw * fx
            cy = iy + ih * fy
            s = 15 * scale
            top = f"M{cx} {cy - s}L{cx + s} {cy - s * 0.5}L{cx} {cy}L{cx - s} {cy - s * 0.5}Z"
            left = f"M{cx - s} {cy - s * 0.5}L{cx} {cy}L{cx} {cy + s}L{cx - s} {cy + s * 0.5}Z"
            right = f"M{cx + s} {cy - s * 0.5}L{cx} {cy}L{cx} {cy + s}L{cx + s} {cy + s * 0.5}Z"
            out.append(path(top, fill=color, opacity=0.20))
            out.append(path(left, fill=color, opacity=0.10))
            out.append(path(right, fill=color, opacity=0.30))
            out.append(path(top, stroke=color, width=1, opacity=0.75))
            out.append(path(left, stroke=color, width=1, opacity=0.5))
            out.append(path(right, stroke=color, width=1, opacity=0.5))
    elif kind == "document":
        # A sheet with lines and a verification check.
        sx, sy, sw, sh = ix + 8, iy + 2, iw - 16, ih - 6
        out.append(rect(sx, sy, sw, sh, fill=PANEL, stroke=BORDER_2, rx=2))
        out.append(rect(sx + 6, sy + 6, sw * 0.5, 2.6, fill=TEXT, rx=1.3, opacity=0.85))
        out.append(line(sx, sy + 14, sx + sw, sy + 14, BORDER, 1, 0.9))
        for i in range(4):
            out.append(rect(sx + 6, sy + 20 + i * 8, sw * (0.78 - i * 0.1), 2, fill=FAINT, rx=1, opacity=0.6 - i * 0.07))
        out.append(circle(sx + sw - 13, sy + sh - 13, 7.5, fill=color, opacity=0.12))
        out.append(circle(sx + sw - 13, sy + sh - 13, 7.5, stroke=color, width=1, opacity=0.6))
        out.append(
            path(
                f"M{sx + sw - 16.5} {sy + sh - 13}l2.4 2.6 4-5",
                stroke=color,
                width=1.5,
                opacity=0.95,
                extra='stroke-linecap="round" stroke-linejoin="round"',
            )
        )
    else:  # ballot
        for i, frac in enumerate((0.72, 0.44, 0.28)):
            by = iy + 6 + i * 20
            out.append(circle(ix + 4, by + 4, 3.2, stroke=color if i == 0 else FAINT, width=1, opacity=0.9 if i == 0 else 0.5))
            if i == 0:
                out.append(circle(ix + 4, by + 4, 1.5, fill=color, opacity=0.9))
            out.append(rect(ix + 12, by, iw - 12, 8, fill=PANEL, stroke=BORDER, rx=4))
            out.append(rect(ix + 12, by, (iw - 12) * frac, 8, fill=color, rx=4, opacity=0.55 if i == 0 else 0.2))
            out.append(rect(ix + 12, by + 12, iw * 0.3, 1.8, fill=FAINT, rx=0.9, opacity=0.35))
    return "".join(out)


def featured_card(
    profile: Profile,
    index: int,
    x: float,
    y: float,
    w: float,
    h: float,
    name: str,
    color: str,
    initial: str,
    badge: str,
    description: str,
    tags: Sequence[str],
    small: bool = False,
) -> str:
    repo = project(profile, name)
    out = [rect(x, y, w, h, fill=PANEL, stroke=BORDER)]
    pad = 22 if small else 24
    art_w = 104 if small else 120
    art_h = 80 if small else 92
    art_x = x + w - pad - art_w
    art_y = y + (44 if small else 48)
    out.append(mock_art(ART_KINDS[initial], art_x, art_y, art_w, art_h, color))
    out.append(text(x + pad, y + (30 if small else 32), f"{index:02d}", 9, color, "mono", ls=1.4))
    badge_w = pill_width(badge, 8, 10)
    out.append(
        pill(
            art_x - 10 - badge_w,
            y + (20 if small else 22),
            badge,
            color,
            size=8,
            pad=10,
            height=20,
        )
    )
    out.append(text(x + pad, y + (70 if small else 74), name, 26 if small else 30, TEXT, "serif", ls=-0.5))
    body_size = 12.5 if small else 13
    # Wrap to the space left of the vignette, not to a fixed character count.
    wrap_cols = max(24, int((art_x - 14 - (x + pad)) / (body_size * 0.52)))
    out.append(
        paragraph(
            x + pad,
            y + (96 if small else 100),
            textwrap.wrap(description, width=wrap_cols)[:3],
            body_size,
            16.5,
            MUTED,
        )
    )
    # Tag row.
    tx = x + pad
    ty = y + h - (62 if small else 64)
    for i, tag in enumerate(tags):
        tw = pill_width(tag, 7.5, 9)
        if tx + tw > x + w - pad:
            break
        out.append(pill(tx, ty, tag, color if i == 0 else MUTED, size=7.5, pad=9, height=20))
        tx += tw + 5
    # Footer row, separated by a hairline.
    out.append(line(x + pad, y + h - 38, x + w - pad, y + h - 38, BORDER, 1, 0.9))
    lang = repo.get("language") or "TypeScript"
    stars = int(repo.get("stargazers_count", 0))
    ly = y + h - 20
    out.append(circle(x + pad + 4, ly - 3, 3.2, fill=MUTED))
    out.append(text(x + pad + 13, ly, lang, 9, DIM, "mono", ls=0.7))
    out.append(star(x + w - pad - 40, ly - 11, 11, ACCENT, 0.9))
    out.append(text(x + w - pad, ly, str(stars), 9.5, MUTED, "mono", anchor="end"))
    return "".join(out)


def work(profile: Profile) -> str:
    w, h = 1200, 980
    out = [
        section_bg(w, h),
        section_header(w, "03", "Selected Work", "Four builds that show the range.", "OPEN SOURCE / LIVE"),
    ]
    for i, (name, color, initial, badge, description, tags) in enumerate(FEATURED_META):
        col, row = i % 2, i // 2
        out.append(
            featured_card(
                profile,
                i + 1,
                48 + col * 560,
                214 + row * 220,
                544,
                204,
                name,
                color,
                initial,
                badge,
                description,
                tags,
            )
        )
    out.append(text(48, 678, "MORE WORK / REPO MAP", 9, ACCENT, "mono", ls=1.6))
    out.append(text(1152, 678, "12 MORE REPOSITORIES", 9, FAINT, "mono", anchor="end", ls=1.2))
    out.append(line(48, 690, 1152, 690, BORDER))
    for i, (label, color, items) in enumerate(WORK_CLUSTERS):
        cx = 48 + i * 280
        out.append(diamond(cx + 4, 716, 8, ACCENT))
        out.append(text(cx + 16, 720, label, 10, TEXT, "mono", ls=1.3))
        out.append(text(cx + 264, 720, f"{len(items):02d}", 8, FAINT, "mono", anchor="end", ls=0.8))
        out.append(line(cx, 732, cx + 264, 732, BORDER, 1, 0.8))
        for j, (repo_name, subtitle) in enumerate(items):
            iy = 760 + j * 38
            out.append(text(cx, iy, repo_name, 13.5, TEXT, weight=600, ls=-0.2))
            out.append(text(cx, iy + 14, subtitle, 9, DIM, "mono", ls=0.6))
            out.append(arrow(cx + 250, iy - 9, 11, FAINT, 0.7))
    out.append(
        text(
            600,
            892,
            "LOCAL-FIRST BY DEFAULT   ·   EVIDENCE OVER VIBES   ·   SHIP, THEN REFINE",
            9.5,
            DIM,
            "mono",
            anchor="middle",
            ls=1.5,
        )
    )
    out.append(section_footer(w, "03 / SELECTED WORK", "NEXT / MOMENTUM  →", h))
    return svg(
        w,
        h,
        "03 Selected work — AksesAI, StockSpace, FormaAI, commons-mini-dao",
        "Four featured projects by Zoeeex: AksesAI, StockSpace, FormaAI, and commons-mini-dao, plus a map of more repositories.",
        "".join(out),
    )


def work_mobile(profile: Profile) -> str:
    w, h = 640, 1520
    out = [
        section_bg(w, h),
        section_header_m(w, "03", "Selected Work", "Four builds that show the range."),
    ]
    for i, (name, color, initial, badge, description, tags) in enumerate(FEATURED_META):
        out.append(
            featured_card(
                profile,
                i + 1,
                24,
                180 + i * 224,
                592,
                210,
                name,
                color,
                initial,
                badge,
                description,
                tags,
                small=True,
            )
        )
    out.append(text(24, 1102, "MORE WORK / REPO MAP", 9.5, ACCENT, "mono", ls=1.5))
    out.append(text(616, 1102, "12 MORE REPOSITORIES", 9, FAINT, "mono", anchor="end", ls=1.0))
    out.append(line(24, 1114, 616, 1114, BORDER))
    for i, (label, color, items) in enumerate(WORK_CLUSTERS):
        col, row = i % 2, i // 2
        cx = 24 + col * 304
        cy = 1138 + row * 150
        out.append(diamond(cx + 4, cy + 4, 8, ACCENT))
        out.append(text(cx + 16, cy + 8, label, 9.5, TEXT, "mono", ls=1.2))
        out.append(text(cx + 288, cy + 8, f"{len(items):02d}", 8, FAINT, "mono", anchor="end", ls=0.8))
        out.append(line(cx, cy + 20, cx + 288, cy + 20, BORDER, 1, 0.8))
        for j, (repo_name, subtitle) in enumerate(items):
            iy = cy + 46 + j * 30
            out.append(text(cx, iy, repo_name, 13, TEXT, weight=600, ls=-0.2))
            out.append(text(cx, iy + 13, subtitle, 8.5, DIM, "mono", ls=0.5))
            out.append(arrow(cx + 274, iy - 9, 10, FAINT, 0.65))
    out.append(
        text(
            320,
            1440,
            "LOCAL-FIRST BY DEFAULT  ·  EVIDENCE OVER VIBES  ·  SHIP, THEN REFINE",
            9,
            DIM,
            "mono",
            anchor="middle",
            ls=0.8,
        )
    )
    out.append(section_footer(w, "03 / SELECTED WORK", "NEXT / MOMENTUM  →", h, pad=24, size=9.5))
    return svg(
        w,
        h,
        "03 Selected work — mobile",
        "Mobile selected work section featuring AksesAI, StockSpace, FormaAI, commons-mini-dao, and a map of more repositories.",
        "".join(out),
    )


# ---------------------------------------------------------------------------
# 04 / Momentum
# ---------------------------------------------------------------------------


def month_highlight(profile: Profile) -> tuple[str, int]:
    totals: dict[str, int] = {}
    for day, value in profile.contributions.items():
        totals[day[:7]] = totals.get(day[:7], 0) + value
    key, value = max(totals.items(), key=lambda item: item[1])
    return datetime.strptime(key, "%Y-%m").strftime("%b %Y").upper(), value


def best_day_label(profile: Profile) -> str:
    day, _ = max(profile.contributions.items(), key=lambda item: item[1])
    parsed = datetime.strptime(day, "%Y-%m-%d")
    return f"{parsed.strftime('%b')} {parsed.day}"


def stat_card(
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    value: str,
    foot: str,
    color: str,
    small: bool = False,
    dark: bool = False,
) -> str:
    if dark:
        out = [rect(x, y, w, h, fill=TEXT, stroke=TEXT)]
        label_color = "#B9AF9C"
        value_color = BG
        foot_color = "#8F8573"
        rule_color = ACCENT_SOFT
    else:
        out = [panel(x, y, w, h)]
        label_color = DIM
        value_color = TEXT
        foot_color = FAINT
        rule_color = ACCENT
    out.append(rect(x + (18 if small else 20), y + (18 if small else 22), 18, 1.6, fill=rule_color))
    out.append(text(x + (18 if small else 20), y + (34 if small else 42), label, 8.5 if small else 9, label_color, "mono", ls=1.2))
    out.append(text(x + (18 if small else 20), y + (74 if small else 92), value, 40 if small else 46, value_color, "serif", ls=-0.6))
    out.append(text(x + (18 if small else 20), y + (94 if small else 114), foot, 8 if small else 8.5, foot_color, "mono", ls=0.7))
    return "".join(out)


def momentum(profile: Profile) -> str:
    w, h = 1200, 770
    out = [
        section_bg(w, h),
        section_header(w, "04", "Momentum", "A year of commits, not promises.", "LAST 12 MONTHS / LIVE"),
    ]
    stats = [
        ("CONTRIBUTIONS", fmt(profile.total_contributions), "SINCE DEC 2025", ACCENT),
        ("ACTIVE DAYS", fmt(profile.active_days), "OF 366 DAYS", ACCENT),
        ("CURRENT STREAK", fmt(profile.current_streak), "DAYS AND COUNTING", ACCENT),
        ("LONGEST STREAK", fmt(profile.longest_streak), "PERSONAL BEST", ACCENT),
        ("BEST DAY", fmt(profile.best_day), "SINGLE-DAY PEAK", ACCENT),
    ]
    for i, (label, value, foot, color) in enumerate(stats):
        out.append(
            stat_card(
                48 + i * 224,
                214,
                208,
                132,
                label,
                value,
                foot,
                color,
                dark=(label == "CURRENT STREAK"),
            )
        )

    px, py, pw, ph = 48, 370, 1104, 306
    out.append(panel(px, py, pw, ph))
    out.append(live_dot(px + 28, py + 30))
    out.append(text(px + 40, py + 34, "CONTRIBUTION LOG", 9.5, ACCENT, "mono", ls=1.4))
    out.append(text(px + pw - 28, py + 34, "EVERY PUBLIC COMMIT / 366 DAYS", 8.5, DIM, "mono", anchor="end", ls=1.0))
    out.append(line(px + 28, py + 50, px + pw - 28, py + 50, BORDER))

    days = sorted(profile.contributions.items())
    gx, gy, cell, gap = 110, 430, 15, 3
    out.append(heatmap(gx, gy, cell, gap, days, HEAT, label_color=DIM, label_size=8))
    first = days[0][0]
    fy, fm, fd = map(int, first.split("-"))
    pad = date(fy, fm, fd).weekday()
    last_idx = pad + len(days) - 1
    lx = gx + (last_idx // 7) * (cell + gap)
    ly = gy + (last_idx % 7) * (cell + gap)
    out.append(circle(lx + cell / 2, ly + cell / 2, cell * 0.62, fill="none", stroke=ACCENT, width=1.2, extra='class="ring"'))
    out.append(rect(lx - 2, ly - 2, cell + 4, cell + 4, fill="none", stroke=ACCENT, rx=2, opacity=0.95))

    out.append(line(px + 28, py + 220, px + pw - 28, py + 220, BORDER))
    out.append(text(px + 28, py + 246, "EACH CELL = ONE DAY  ·  HOVER FOR DETAIL", 8.5, DIM, "mono", ls=0.9))
    top_month, top_value = month_highlight(profile)
    avg = profile.total_contributions / max(1, len(profile.contributions))
    out.append(
        text(
            px + 28,
            py + 276,
            f"MOST ACTIVE  {top_month}  ·  {fmt(top_value)} CONTRIBUTIONS",
            9,
            ACCENT,
            "mono",
            ls=1.0,
        )
    )
    out.append(
        text(
            px + pw - 28,
            py + 276,
            f"AVG {avg:.1f} / DAY  ·  BEST {profile.best_day} ON {best_day_label(profile).upper()}",
            9,
            MUTED,
            "mono",
            anchor="end",
            ls=0.8,
        )
    )
    legend_x = px + pw - 150
    out.append(text(legend_x, py + 246, "LESS", 8, DIM, "mono", ls=0.8))
    for i, color in enumerate(HEAT):
        out.append(rect(legend_x + 28 + i * 15, py + 238, 12, 12, fill=color, rx=2))
    out.append(text(legend_x + 108, py + 246, "MORE", 8, MUTED, "mono", ls=0.8))
    out.append(section_footer(w, "04 / MOMENTUM", "NEXT / CONTACT  →", h))
    return svg(
        w,
        h,
        "04 Momentum — a year of contributions",
        f"GitHub momentum for zann06: {profile.total_contributions} contributions across {profile.active_days} active days, a {profile.longest_streak}-day longest streak, and a {profile.best_day}-contribution best day.",
        "".join(out),
    )


def momentum_mobile(profile: Profile) -> str:
    w, h = 640, 880
    out = [
        section_bg(w, h),
        section_header_m(w, "04", "Momentum", "A year of commits, not promises."),
    ]
    stats = [
        ("CONTRIBUTIONS", fmt(profile.total_contributions), "SINCE DEC 2025", ACCENT),
        ("ACTIVE DAYS", fmt(profile.active_days), "OF 366 DAYS", ACCENT),
        ("LONGEST STREAK", fmt(profile.longest_streak), "PERSONAL BEST", ACCENT),
        ("BEST DAY", fmt(profile.best_day), "SINGLE-DAY PEAK", ACCENT),
    ]
    for i, (label, value, foot, color) in enumerate(stats):
        col, row = i % 2, i // 2
        out.append(stat_card(24 + col * 304, 180 + row * 116, 288, 104, label, value, foot, color, small=True))

    sx, sy, sw, sh = 24, 416, 592, 72
    out.append(rect(sx, sy, sw, sh, fill=TEXT, stroke=TEXT))
    out.append(live_dot(sx + 26, sy + 30, ACCENT_SOFT))
    out.append(text(sx + 38, sy + 34, "CURRENT STREAK", 9.5, ACCENT_SOFT, "mono", ls=1.3))
    out.append(text(sx + sw - 24, sy + 48, f"{profile.current_streak} DAYS", 30, BG, "serif", anchor="end", ls=-0.4))
    out.append(text(sx + 38, sy + 54, f"PERSONAL BEST {profile.longest_streak} · KEEP SHOWING UP", 8, "#B9AF9C", "mono", ls=0.6))

    px, py, pw, ph = 24, 504, 592, 300
    out.append(panel(px, py, pw, ph))
    out.append(live_dot(px + 26, py + 30))
    out.append(text(px + 38, py + 34, "CONTRIBUTION LOG", 9.5, ACCENT, "mono", ls=1.3))
    out.append(text(px + pw - 24, py + 34, f"{fmt(profile.total_contributions)} TOTAL", 8.5, DIM, "mono", anchor="end", ls=1.0))
    out.append(line(px + 24, py + 50, px + pw - 24, py + 50, BORDER))

    days = sorted(profile.contributions.items())
    gx, gy, cell, gap = 64, 590, 8, 2
    out.append(heatmap(gx, gy, cell, gap, days, HEAT, label_color=DIM, label_size=7))
    first = days[0][0]
    fy, fm, fd = map(int, first.split("-"))
    pad = date(fy, fm, fd).weekday()
    last_idx = pad + len(days) - 1
    lx = gx + (last_idx // 7) * (cell + gap)
    ly = gy + (last_idx % 7) * (cell + gap)
    out.append(circle(lx + cell / 2, ly + cell / 2, cell * 0.7, fill="none", stroke=ACCENT, width=1.2, extra='class="ring"'))
    out.append(rect(lx - 1.5, ly - 1.5, cell + 3, cell + 3, fill="none", stroke=ACCENT, rx=1.5, opacity=0.95))

    out.append(line(px + 24, py + 180, px + pw - 24, py + 180, BORDER))
    top_month, top_value = month_highlight(profile)
    out.append(text(px + 24, py + 204, "EACH CELL = ONE DAY", 8.5, DIM, "mono", ls=0.8))
    out.append(text(px + pw - 24, py + 204, f"MOST ACTIVE {top_month} · {fmt(top_value)}", 8.5, ACCENT, "mono", anchor="end", ls=0.6))
    legend_x = px + pw / 2 - 64
    out.append(text(legend_x, py + 240, "LESS", 8, DIM, "mono", ls=0.8))
    for i, color in enumerate(HEAT):
        out.append(rect(legend_x + 28 + i * 15, py + 232, 12, 12, fill=color, rx=2))
    out.append(text(legend_x + 108, py + 240, "MORE", 8, MUTED, "mono", ls=0.8))
    avg = profile.total_contributions / max(1, len(profile.contributions))
    out.append(
        text(
            px + 24,
            py + 274,
            f"AVG {avg:.1f} / DAY  ·  BEST {profile.best_day} ON {best_day_label(profile).upper()}",
            8.5,
            MUTED,
            "mono",
            ls=0.7,
        )
    )
    out.append(section_footer(w, "04 / MOMENTUM", "NEXT / CONTACT  →", h, pad=24, size=9.5))
    return svg(
        w,
        h,
        "04 Momentum — mobile",
        f"Mobile GitHub momentum section: {profile.total_contributions} contributions, {profile.active_days} active days, and a {profile.longest_streak}-day longest streak.",
        "".join(out),
    )


# ---------------------------------------------------------------------------
# 05 / Handoff
# ---------------------------------------------------------------------------


def footer(profile: Profile) -> str:
    w, h = 1200, 440
    out = [rect(0, 0, w, h, fill=TEXT), line(48, 1, 1152, 1, "#3A342A")]
    out.append(text(48, 64, "05 / CONTACT", 9.5, ACCENT_SOFT, "mono", ls=2.2))
    out.append(text(44, 152, "Let's build", 80, BG, "serif", ls=-1.2))
    out.append(text(44, 232, "something real.", 80, ACCENT_SOFT, "serif", ls=-1.2))
    out.append(paragraph(48, 274, ["Open to internships, freelance, and ambitious open-source."], 16, 25, "#B9AF9C"))
    out.append(text(48, 304, "REPLIES VIA GITHUB  ·  INDONESIA (GMT+7)  ·  REMOTE-FRIENDLY", 9, "#8F8573", "mono", ls=1.0))

    # Right: contact rows, each with a hairline and a quiet arrow.
    rows = len(LINKS)
    top, step = 92, 64
    out.append(line(752, 56, 752, top + (rows - 1) * step + 34, "#3A342A", 1, 0.9))
    for i, (label, value, _url) in enumerate(LINKS):
        ly = top + i * step
        out.append(text(792, ly, label, 8.5, "#8F8573", "mono", ls=1.6))
        out.append(text(792, ly + 24, value, 16, BG, weight=400, ls=-0.1))
        out.append(arrow(1114, ly + 6, 14, ACCENT_SOFT, 0.9))
        out.append(line(792, ly + 40, 1152, ly + 40, "#3A342A", 1, 0.9))
    out.append(text(792, top + rows * step + 4, "STATUS", 8.5, "#8F8573", "mono", ls=1.6))
    out.append(live_dot(792, top + rows * step + 22, ACCENT_SOFT))
    out.append(text(804, top + rows * step + 26, "OPEN TO SELECTED WORK", 12.5, ACCENT_SOFT, "mono", ls=1.2))

    # Contribution wave: real weekly data, drawn as a soft filled curve.
    vals = profile.weekly_values[-52:]
    out.append(
        waveform(
            48,
            320,
            1104,
            40,
            vals,
            ACCENT_SOFT,
            width=1.3,
            opacity=0.72,
        )
    )
    out.append(line(48, 362, 1152, 362, "#3A342A", 1, 0.9))
    out.append(line(48, 396, 1152, 396, "#3A342A"))
    out.append(text(48, 420, "© 2026 ZOEEEX", 8.5, "#8F8573", "mono", ls=1.3))
    out.append(text(600, 420, "PYTHON + SVG  /  UPDATED DAILY", 8.5, "#8F8573", "mono", anchor="middle", ls=1.3))
    out.append(text(1152, 420, "THANK YOU FOR READING.", 8.5, "#B9AF9C", "mono", anchor="end", ls=1.3))
    return svg(
        w,
        h,
        "Let's build something real — contact Zoeeex",
        "Closing section with links to Zoeeex's GitHub, portfolio, and repositories.",
        "".join(out),
    )


def footer_mobile(profile: Profile) -> str:
    w, h = 640, 720
    out = [rect(0, 0, w, h, fill=TEXT), line(24, 1, 616, 1, "#3A342A")]
    out.append(text(24, 52, "05 / CONTACT", 10, ACCENT_SOFT, "mono", ls=2.0))
    out.append(text(22, 124, "Let's build", 60, BG, "serif", ls=-0.8))
    out.append(text(22, 186, "something real.", 60, ACCENT_SOFT, "serif", ls=-0.8))
    out.append(paragraph(24, 226, ["Open to internships, freelance, and", "ambitious open-source."], 16, 24, "#B9AF9C"))
    out.append(text(24, 280, "REPLIES VIA GITHUB  ·  INDONESIA (GMT+7)", 9.5, "#8F8573", "mono", ls=0.9))

    rows = len(LINKS)
    top, step = 322, 68
    for i, (label, value, _url) in enumerate(LINKS):
        ly = top + i * step
        out.append(text(24, ly, label, 9, "#8F8573", "mono", ls=1.6))
        out.append(text(24, ly + 24, value, 16, BG, ls=-0.1))
        out.append(arrow(592, ly + 5, 14, ACCENT_SOFT, 0.9))
        out.append(line(24, ly + 40, 616, ly + 40, "#3A342A", 1, 0.9))
    out.append(live_dot(24, top + rows * step + 12, ACCENT_SOFT))
    out.append(text(36, top + rows * step + 16, "OPEN TO SELECTED WORK", 12, ACCENT_SOFT, "mono", ls=1.1))

    out.append(
        waveform(
            24,
            570,
            592,
            34,
            profile.weekly_values[-40:],
            ACCENT_SOFT,
            width=1.2,
            opacity=0.65,
        )
    )
    out.append(line(24, 630, 616, 630, "#3A342A"))
    out.append(text(24, 662, "© 2026 ZOEEEX", 9, "#8F8573", "mono", ls=1.0))
    out.append(text(616, 662, "THANK YOU FOR READING.", 9, "#B9AF9C", "mono", anchor="end", ls=0.9))
    return svg(
        w,
        h,
        "Let's build something real — contact (mobile)",
        "Mobile closing section with links to GitHub, portfolio, and repositories.",
        "".join(out),
    )


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

SECTIONS = [
    ("hero", hero),
    ("hero-mobile", hero_mobile),
    ("identity", identity),
    ("identity-mobile", identity_mobile),
    ("toolkit", toolkit),
    ("toolkit-mobile", toolkit_mobile),
    ("work", work),
    ("work-mobile", work_mobile),
    ("momentum", momentum),
    ("momentum-mobile", momentum_mobile),
    ("footer", footer),
    ("footer-mobile", footer_mobile),
]


def assert_private_free(name: str, payload: str) -> None:
    """Fail the build if any private token leaks into *visible* SVG text.

    Only text nodes are inspected; numeric path data and coordinates would
    otherwise trigger false positives. Leak reports are redacted, so a failing
    build never echoes the private term itself.
    """
    visible = " ".join(re.findall(r">([^<>]+)<", payload))
    leaks = find_leaks(visible)
    if leaks:
        raise SystemExit(f"Refusing to write {name}: {', '.join(leaks)}")


def build_all(profile: Profile) -> None:
    Path("assets").mkdir(exist_ok=True)
    written = []
    for name, factory in SECTIONS:
        markup = factory(profile)
        assert_private_free(name, markup)
        (Path("assets") / f"{name}.svg").write_text(markup, encoding="utf-8")
        written.append(name)
    print("wrote " + ", ".join(written))


if __name__ == "__main__":
    if not has_private_denylist():
        print(
            "warning: no private denylist configured; run with a local "
            "privacy-denylist.txt or the PRIVACY_DENYLIST secret for full "
            "coverage",
            file=sys.stderr,
        )
    build_all(refresh() if "--refresh" in sys.argv else load())

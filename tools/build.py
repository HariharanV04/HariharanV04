"""Builds every drawing in assets/ for the GitHub profile README.

Stdlib only. Run:
    python tools/build.py            # rebuild all SVGs from data/contrib.json
    python tools/build.py --fetch    # also refresh data/contrib.json from GitHub
                                     # (needs GH_TOKEN or GITHUB_TOKEN in the env)

Design: one "model card" system. Near-black paper, warm ink, amber only for
signal. System fonts only (GitHub serves README images through a proxy that
blocks web fonts). Every animation is CSS inside the SVG and stops under
prefers-reduced-motion.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "data" / "contrib.json"
LOGIN = "HariharanV04"

BG = "#080a0e"
PANEL = "#0d1016"
LINE = "#1c212b"
LINE2 = "#2b313d"
INK = "#ece9e2"
MUTE = "#8d929c"
DIM = "#5c626d"
AMBER = "#ec8b27"
AMBER2 = "#f7b469"
AMBER_DEEP = "#3b2410"

MONO = "ui-monospace,'SFMono-Regular','JetBrains Mono','Cascadia Mono',Consolas,'Liberation Mono',monospace"
SANS = "'Segoe UI',Inter,'Helvetica Neue',Helvetica,Arial,sans-serif"

BASE_CSS = f"""
.mono{{font-family:{MONO};}}
.sans{{font-family:{SANS};}}
.label{{font-family:{MONO};font-size:12px;letter-spacing:3px;fill:{MUTE};}}
.tag{{font-family:{MONO};font-size:12px;letter-spacing:3px;fill:{AMBER};}}
@keyframes draw{{to{{stroke-dashoffset:0;}}}}
@keyframes fadein{{from{{opacity:0;}}to{{opacity:1;}}}}
@keyframes pulse{{0%,100%{{opacity:.25;}}50%{{opacity:1;}}}}
@keyframes march{{to{{stroke-dashoffset:-16;}}}}
@keyframes blink{{0%,49%{{opacity:1;}}50%,100%{{opacity:0;}}}}
.draw{{animation:draw 1.6s ease-out .2s forwards;}}
.fade{{opacity:0;animation:fadein .8s ease-out forwards;}}
.pulse{{animation:pulse 2.6s ease-in-out infinite;}}
.flow{{stroke-dasharray:4 4;animation:march 1s linear infinite;}}
.blink{{animation:blink 1.1s steps(1) infinite;}}
@media (prefers-reduced-motion:reduce){{
  *{{animation:none !important;}}
  .draw{{stroke-dashoffset:0 !important;}}
  .fade{{opacity:1 !important;}}
  .motion{{display:none;}}
}}
"""


def t(x, y, s, cls="", size=None, fill=None, weight=None, anchor=None, extra=""):
    attrs = [f'x="{x:g}"', f'y="{y:g}"']
    if cls:
        attrs.append(f'class="{cls}"')
    if size:
        attrs.append(f'font-size="{size}"')
    if fill:
        attrs.append(f'fill="{fill}"')
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if extra:
        attrs.append(extra)
    return f"<text {' '.join(attrs)}>{escape(s)}</text>"


def mono_w(s, size):
    """Approximate width of monospace text (0.6em per glyph)."""
    return len(s) * size * 0.6


def svg(w, h, label, body, css=""):
    label = escape(label, {'"': "&quot;"})
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">\n'
        f"<title>{label}</title>\n<style>{BASE_CSS}{css}</style>\n{body}\n</svg>\n"
    )


def paper(w, h, grid=True, r=14):
    out = [
        "<defs>",
        f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="1" cy="1" r="1" fill="{LINE}"/></pattern>',
        "</defs>",
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="{BG}" stroke="{LINE2}"/>',
    ]
    if grid:
        out.append(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="url(#dots)"/>')
    return "\n".join(out)


def chip(x, y, s, size=13, fill=PANEL, stroke=LINE2, color=INK, dot=None):
    w = mono_w(s, size) + 26 + (12 if dot else 0)
    h = size + 15
    out = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h}" rx="{h/2:g}" fill="{fill}" stroke="{stroke}"/>'
    tx = x + 13
    if dot:
        out += f'<circle cx="{x+15:g}" cy="{y+h/2:g}" r="3.2" fill="{dot}"/>'
        tx += 12
    out += t(tx, y + h / 2 + size * 0.35, s, "mono", size, color)
    return out, w


# --------------------------------------------------------------------------
# hero
# --------------------------------------------------------------------------

def hero():
    W, H = 1200, 460
    b = [paper(W, H)]

    # left: identity
    x = 64
    b.append(f'<circle cx="{x+4}" cy="74" r="4" fill="{AMBER}" class="pulse"/>')
    b.append(t(x + 18, 78, "MODEL CARD  ·  hariharanv04  ·  rev 2026.12", "label"))
    b.append(t(x - 3, 166, "Hariharan V", "sans", 74, INK, 700, extra='letter-spacing="-1.5"'))
    b.append(t(x, 214, "Gen AI engineer.", "sans", 25, AMBER, 600))
    b.append(t(x, 246, "I train, fine-tune and ship language models.", "sans", 22, MUTE))

    rows = [
        ("role", "Gen AI developer @ ITResonance"),
        ("focus", "pretraining · fine-tuning (SFT, GRPO) · agents"),
        ("stack", "Python · PyTorch · SAP BTP · Cloudflare"),
        ("based", "Chennai, India"),
    ]
    y = 298
    for i, (k, v) in enumerate(rows):
        d = 0.5 + i * 0.12
        b.append(
            f'<g class="fade" style="animation-delay:{d:.2f}s">'
            + t(x, y, k, "mono", 14, DIM)
            + t(x + 76, y, v, "mono", 14, INK)
            + "</g>"
        )
        y += 26

    # right: attention figure — the query token attends to every earlier token
    tokens = ["I", "train", "small", "models", "from", "scratch"]
    tx, ty, gap = 640, 318, 12
    boxes = []
    for s in tokens:
        w = mono_w(s, 15) + 24
        boxes.append((tx, w, s))
        tx += w + gap
    qx = tx  # query box (next token)
    qw = 58
    weights = [0.30, 0.95, 0.45, 0.85, 0.25, 0.70]
    qcx = qx + qw / 2

    b.append(t(640, 96, "FIG. 1  ·  ATTENTION FROM THE NEXT TOKEN", "label"))
    b.append(f'<path d="M640 108H1140" stroke="{LINE2}" stroke-width="1"/>')

    for i, ((bx, bw, s), wgt) in enumerate(zip(boxes, weights)):
        cx = bx + bw / 2
        span = qcx - cx
        peak = ty - 26 - span * 0.55
        sw = 1 + wgt * 3.2
        delay = i * 0.35
        b.append(
            f'<path d="M{qcx:g} {ty-4} Q{(cx+qcx)/2:g} {peak:g} {cx:g} {ty-4}" fill="none" '
            f'stroke="{AMBER}" stroke-width="{sw:.2f}" stroke-linecap="round" opacity="{0.18+wgt*0.6:.2f}"/>'
        )
        b.append(
            f'<path class="motion pulse" style="animation-delay:{delay:.2f}s" '
            f'd="M{qcx:g} {ty-4} Q{(cx+qcx)/2:g} {peak:g} {cx:g} {ty-4}" fill="none" '
            f'stroke="{AMBER2}" stroke-width="{sw:.2f}" stroke-linecap="round" opacity="0"/>'
        )
        if wgt > 0.8:  # label the strong links at the arc's apex
            b.append(t((cx + qcx) / 2, (ty - 4 + peak) / 2 - 6, f"{wgt:.2f}", "mono", 11, MUTE, anchor="middle"))

    for (bx, bw, s), wgt in zip(boxes, weights):
        b.append(
            f'<rect x="{bx:g}" y="{ty}" width="{bw:g}" height="34" rx="7" fill="{PANEL}" '
            f'stroke="{AMBER if wgt > 0.8 else LINE2}"/>'
        )
        b.append(t(bx + bw / 2, ty + 22, s, "mono", 15, INK, anchor="middle"))
    b.append(
        f'<rect x="{qx:g}" y="{ty}" width="{qw}" height="34" rx="7" fill="{AMBER_DEEP}" stroke="{AMBER}"/>'
    )
    b.append(f'<rect class="blink" x="{qcx-5:g}" y="{ty+9}" width="10" height="16" fill="{AMBER}"/>')
    b.append(t(640, ty + 62, "q = next token  ·  stroke width = attention weight", "mono", 12, DIM))

    # bottom rail: the pipeline I work across
    stages = ["data", "tokenizer", "pretrain", "fine-tune", "eval", "agent", "ship"]
    y0 = 420
    x0, x1 = 64, 1136
    b.append(f'<path d="M{x0} {y0}H{x1}" stroke="{LINE2}" stroke-width="1"/>')
    b.append(
        f'<path class="draw" d="M{x0} {y0}H{x1}" stroke="{AMBER}" stroke-width="1.5" '
        f'stroke-dasharray="{x1-x0}" stroke-dashoffset="{x1-x0}"/>'
    )
    step = (x1 - x0) / (len(stages) - 1)
    for i, s in enumerate(stages):
        sx = x0 + i * step
        b.append(f'<circle cx="{sx:g}" cy="{y0}" r="4.5" fill="{BG}" stroke="{AMBER}" stroke-width="1.5"/>')
        anchor = "start" if i == 0 else ("end" if i == len(stages) - 1 else "middle")
        b.append(t(sx, y0 - 14, s.upper(), "mono", 11, MUTE, anchor=anchor, extra='letter-spacing="2"'))
    b.append(
        f'<circle class="motion" r="3" fill="{AMBER2}" cx="{x0}" cy="{y0}">'
        f'<animate attributeName="cx" from="{x0}" to="{x1}" dur="7s" repeatCount="indefinite"/></circle>'
    )
    return svg(W, H, "Hariharan V, Gen AI engineer. I train, fine-tune and ship language models.", "\n".join(b))


# --------------------------------------------------------------------------
# buttons and section dividers
# --------------------------------------------------------------------------

def button(title, sub):
    W, H = 240, 60
    b = [
        f'<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12"/></clipPath>',
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{PANEL}" stroke="{LINE2}"/>',
        f'<rect x="0" y="0" width="5" height="{H}" fill="{AMBER}" clip-path="url(#c)"/>',
        t(22, 27, title, "mono", 14, INK, 700, extra='letter-spacing="2.5"'),
        t(22, 46, sub, "mono", 12, MUTE),
        t(W - 22, 36, "↗", "sans", 20, AMBER, anchor="end"),
    ]
    return svg(W, H, f"{title} — {sub}", "\n".join(b))


def divider(num, name, right):
    W, H = 1200, 64
    nx = 2
    name_x = nx + mono_w(num, 14) + 18
    line_x = name_x + mono_w(name, 15) + len(name) * 4 + 24
    rx = W - 2 - mono_w(right, 12) - len(right) * 3 - 20
    b = [
        t(nx, 40, num, "mono", 14, AMBER, 700),
        t(name_x, 40, name, "mono", 15, INK, 700, extra='letter-spacing="4"'),
        f'<path class="draw" d="M{line_x:g} 35H{rx:g}" stroke="{LINE2}" stroke-width="1" '
        f'stroke-dasharray="{rx-line_x:g}" stroke-dashoffset="{rx-line_x:g}"/>',
        t(W - 2, 40, right, "label", anchor="end"),
    ]
    return svg(W, H, f"{num} {name}", "\n".join(b))


# --------------------------------------------------------------------------
# featured project sheets
# --------------------------------------------------------------------------

def sheet(kicker, title, lines, facts, tags, figure, label):
    W, H = 1200, 360
    b = [paper(W, H)]
    x = 48
    b.append(t(x, 62, kicker, "tag"))
    b.append(t(x - 2, 112, title, "sans", 42, INK, 700, extra='letter-spacing="-0.5"'))
    y = 148
    for ln in lines:
        b.append(t(x, y, ln, "sans", 17, MUTE))
        y += 25
    y += 12
    for f in facts:
        b.append(t(x, y, "▸", "mono", 13, AMBER))
        b.append(t(x + 20, y, f, "mono", 13, INK))
        y += 23
    cx = x
    for s in tags:
        c, w = chip(cx, 302, s, 12)
        b.append(c)
        cx += w + 8
    b.append(f'<rect x="600" y="28" width="572" height="304" rx="10" fill="{PANEL}" stroke="{LINE}"/>')
    b.append(figure)
    return svg(W, H, label, "\n".join(b))


def fig_thuli():
    b = []
    b.append(t(624, 58, "FIG. 2  ·  22-LAYER DECODER", "label"))
    # layer stack
    sx, sw = 628, 190
    top, n, lh, lg = 98, 22, 5, 3.4
    for i in range(n):
        y = top + i * (lh + lg)
        b.append(f'<rect x="{sx}" y="{y:.1f}" width="{sw}" height="{lh}" rx="1.5" fill="{LINE2}"/>')
    stack_h = n * (lh + lg) - lg
    # scan: a bright band climbing the stack (bottom → top)
    b.append(
        f'<rect class="motion" x="{sx}" y="{top+stack_h-lh:.1f}" width="{sw}" height="{lh}" rx="1.5" fill="{AMBER}">'
        f'<animate attributeName="y" values="{top+stack_h-lh:.1f};{top:.1f}" dur="3.2s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    yb = top + stack_h
    b.append(f'<rect x="{sx}" y="{yb+12:.1f}" width="{sw}" height="24" rx="5" fill="{AMBER_DEEP}" stroke="{AMBER}"/>')
    b.append(t(sx + sw / 2, yb + 28, "embed 32k × 512", "mono", 11, AMBER2, anchor="middle"))
    b.append(t(sx, top - 9, "lm head (tied to embed)", "mono", 11, DIM))
    b.append(t(sx + sw + 14, top + stack_h / 2 + 4, "× 22", "mono", 13, INK))

    # spec + data mix on the right of the panel
    px = 900
    specs = [("params", "82.7M"), ("dim", "512 · GQA 8/2"), ("ffn", "SwiGLU 1536"),
             ("pos", "RoPE · 2k ctx"), ("tokens", "25.28B"), ("gpus", "free tier only")]
    y = 92
    for k, v in specs:
        b.append(t(px, y, k, "mono", 12, DIM))
        b.append(t(px + 62, y, v, "mono", 12, INK if k != "tokens" else AMBER2))
        y += 21
    mix = [("FineWeb-Edu", 45), ("DCLM", 25), ("FineMath", 12), ("Cosmopedia", 8), ("code", 5), ("chat", 5)]
    shades = [AMBER, "#c9741f", "#a15d1a", "#7a4716", "#5a3612", "#3f270e"]
    bx, bw, by = 900, 248, 244
    b.append(t(bx, by - 10, "PRETRAINING MIX", "label", extra='font-size="11"'))
    cx = bx
    for (name, pct), col in zip(mix, shades):
        w = bw * pct / 100
        b.append(f'<rect x="{cx:.1f}" y="{by}" width="{w-1.5:.1f}" height="12" fill="{col}"/>')
        cx += w
    lx, ly = bx, by + 32
    for i, ((name, pct), col) in enumerate(zip(mix, shades)):
        cxx = lx + (i % 2) * 128
        cyy = ly + (i // 2) * 18
        b.append(f'<rect x="{cxx}" y="{cyy-8}" width="8" height="8" fill="{col}"/>')
        b.append(t(cxx + 14, cyy, f"{name} {pct}%", "mono", 11, MUTE))
    return "\n".join(b)


def fig_forge():
    b = []
    b.append(t(624, 58, "FIG. 3  ·  CONFIG.JSON → 3D", "label"))
    # input field
    b.append(f'<rect x="624" y="74" width="300" height="34" rx="7" fill="{BG}" stroke="{LINE2}"/>')
    b.append(t(638, 96, "Qwen/Qwen3-0.6B", "mono", 13, INK))
    b.append(f'<rect class="blink" x="{638+mono_w("Qwen/Qwen3-0.6B",13)+3:.0f}" y="84" width="8" height="15" fill="{AMBER}"/>')
    b.append(f'<rect x="932" y="74" width="78" height="34" rx="7" fill="{AMBER_DEEP}" stroke="{AMBER}"/>')
    b.append(t(971, 96, "BUILD", "mono", 12, AMBER2, 700, anchor="middle", extra='letter-spacing="2"'))

    # isometric slabs
    def slab(x, y, w, d, h, top, side, front, stroke=LINE2):
        dx, dy = d * 0.9, -d * 0.45
        return (
            f'<path d="M{x} {y} L{x+w} {y} L{x+w+dx} {y+dy} L{x+dx} {y+dy} Z" fill="{top}" stroke="{stroke}"/>'
            f'<path d="M{x+w} {y} L{x+w+dx} {y+dy} L{x+w+dx} {y+dy+h} L{x+w} {y+h} Z" fill="{side}" stroke="{stroke}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{front}" stroke="{stroke}"/>'
        )

    base_x = 660
    layers = [  # (label, y, height, highlight)
        ("lm head", 132, 14, False),
        ("block × 28", 160, 18, False),
        ("block", 192, 18, False),
        ("block", 224, 18, True),
        ("embedding", 268, 14, False),
    ]
    for name, y, h, hi in layers:
        if hi:
            b.append(slab(base_x, y, 220, 40, h, "#4a2d12", "#2f1d0c", AMBER_DEEP, AMBER))
        else:
            b.append(slab(base_x, y, 220, 40, h, "#1a1f29", "#11151c", "#151a22"))
        b.append(t(base_x + 10, y + h - 4, name, "mono", 11, AMBER2 if hi else MUTE))
    # signal arrow up through the stack
    b.append(
        f'<path class="flow" d="M{base_x+250} 300 V138" stroke="{AMBER}" stroke-width="1.5" fill="none"/>'
    )
    # tooltip on highlighted block
    tx, ty = 960, 196
    b.append(f'<path d="M{base_x+262} 230 L{tx} {ty+40}" stroke="{AMBER}" stroke-width="1" fill="none"/>')
    b.append(f'<rect x="{tx}" y="{ty}" width="194" height="92" rx="8" fill="{BG}" stroke="{AMBER}"/>')
    tip = [("attention", "GQA 16q / 8kv"), ("hidden", "1024"), ("mlp", "SwiGLU 3072"), ("norm", "RMS + QK-norm")]
    yy = ty + 22
    for k, v in tip:
        b.append(t(tx + 12, yy, k, "mono", 11, DIM))
        b.append(t(tx + 86, yy, v, "mono", 11, INK))
        yy += 19
    return "\n".join(b)


def fig_relay():
    b = []
    b.append(t(624, 58, "FIG. 4  ·  NAMED CHANNELS ACROSS ACCOUNTS", "label"))
    hub_x, hub_y, hub_w, hub_h = 802, 162, 196, 84
    nodes = [
        (632, 92, "hari-1", "Claude Code · laptop"),
        (632, 238, "hari-2", "Claude Code · tab 2"),
        (1010, 92, "teammate-1", "Claude Code · their PC"),
        (1010, 238, "teammate-2", "Codex · their PC"),
    ]
    hcx, hcy = hub_x + hub_w / 2, hub_y + hub_h / 2
    for i, (x, y, name, sub) in enumerate(nodes):
        w, h = 146, 54
        ncx, ncy = x + w / 2, y + h / 2
        ex = x + w if x < hub_x else x
        hx = hub_x if x < hub_x else hub_x + hub_w
        b.append(f'<path d="M{ex} {ncy} C{(ex+hx)/2} {ncy} {(ex+hx)/2} {hcy} {hx} {hcy}" fill="none" stroke="{LINE2}" stroke-width="1.5"/>')
        b.append(
            f'<path class="flow" style="animation-delay:{i*0.25:.2f}s" d="M{ex} {ncy} C{(ex+hx)/2} {ncy} {(ex+hx)/2} {hcy} {hx} {hcy}" '
            f'fill="none" stroke="{AMBER}" stroke-width="1.5" opacity="{0.9 if i in (0, 2) else 0.35}"/>'
        )
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{BG}" stroke="{LINE2}"/>')
        b.append(t(x + 12, y + 23, name, "mono", 13, INK, 700))
        b.append(t(x + 12, y + 41, sub, "mono", 10, MUTE))
    b.append(f'<rect x="{hub_x}" y="{hub_y}" width="{hub_w}" height="{hub_h}" rx="10" fill="{AMBER_DEEP}" stroke="{AMBER}"/>')
    b.append(t(hcx, hub_y + 30, "team-relay", "mono", 14, AMBER2, 700, anchor="middle"))
    b.append(t(hcx, hub_y + 50, "Worker + D1 · MCP", "mono", 11, INK, anchor="middle"))
    b.append(t(hcx, hub_y + 68, "hari-1-docuflow-1", "mono", 10, MUTE, anchor="middle"))
    b.append(t(624, 318, "waiting for a reply = background curl, zero tokens while idle", "mono", 11, DIM))
    return "\n".join(b)


# --------------------------------------------------------------------------
# skills
# --------------------------------------------------------------------------

SKILLS = [
    ("MODELS", ["pretraining", "fine-tuning · SFT", "LoRA / QLoRA", "RL · GRPO", "tokenizers · BPE", "evals"]),
    ("AGENTS", ["tool use", "MCP servers", "multi-agent", "RAG", "LLM gateways"]),
    ("PLATFORMS", ["SAP BTP", "Cloudflare Workers", "D1 · Durable Obj.", "Hugging Face", "Kaggle · Modal"]),
    ("VISION · 3D", ["MediaPipe", "computer vision", "three.js", "Canvas · WebGL", "motion maths"]),
    ("LANGUAGES", ["Python", "PyTorch", "JavaScript", "TypeScript", "SQL"]),
]
DAILY = {"fine-tuning · SFT", "RL · GRPO", "pretraining", "MCP servers", "tool use", "SAP BTP", "Python", "PyTorch", "Cloudflare Workers", "MediaPipe"}


def skills():
    W = 1200
    col_w = (W - 96) / len(SKILLS)
    rows = max(len(v) for _, v in SKILLS)
    H = 96 + rows * 42 + 56
    b = [paper(W, H)]
    for i, (group, items) in enumerate(SKILLS):
        x = 48 + i * col_w
        b.append(t(x, 62, f"{i+1:02d}", "mono", 12, AMBER, 700))
        b.append(t(x + 28, 62, group, "label", extra='fill="#ece9e2"'))
        b.append(f'<path d="M{x:g} 76H{x+col_w-24:g}" stroke="{LINE2}"/>')
        y = 94
        for j, s in enumerate(items):
            daily = s in DAILY
            c, _ = chip(x, y, s, 12, fill=PANEL, stroke=AMBER if daily else LINE2,
                        color=INK, dot=AMBER if daily else None)
            b.append(f'<g class="fade" style="animation-delay:{0.1 + i*0.08 + j*0.05:.2f}s">{c}</g>')
            y += 42
    y = H - 30
    b.append(f'<circle cx="52" cy="{y-4}" r="3.2" fill="{AMBER}"/>')
    b.append(t(64, y, "= what I use every week", "mono", 12, MUTE))
    return svg(W, H, "Skills: models, agents, platforms, vision and 3D, languages", "\n".join(b))


# --------------------------------------------------------------------------
# checkpoints (timeline)
# --------------------------------------------------------------------------

CHECKPOINTS = [
    ("2025-04", "ckpt-0", "Data analytics", ["SQL, Tableau and", "exploratory analysis"]),
    ("2025-07", "ckpt-1", "RAG on SAP", ["burnout-risk RAG,", "first MCP server"]),
    ("2026-04", "ckpt-2", "Agents", ["model routing, serverless", "GPUs, red-team agents"]),
    ("2026-07", "ckpt-3", "Pretraining", ["Thuli: 83M model,", "25B tokens, from scratch"]),
    ("2026-10", "ckpt-4", "Agent tools · 3D", ["Forge 3D visualizer,", "team-relay MCP"]),
]


def checkpoints():
    W, H = 1200, 196
    b = [paper(W, H)]
    x0, x1, y = 96, 1104, 82
    b.append(f'<path d="M{x0} {y}H{x1}" stroke="{LINE2}" stroke-width="1.5"/>')
    b.append(
        f'<path class="draw" d="M{x0} {y}H{x1}" stroke="{AMBER}" stroke-width="1.5" '
        f'stroke-dasharray="{x1-x0}" stroke-dashoffset="{x1-x0}"/>'
    )
    step = (x1 - x0) / (len(CHECKPOINTS) - 1)
    for i, (date, ck, title, desc) in enumerate(CHECKPOINTS):
        cx = x0 + i * step
        last = i == len(CHECKPOINTS) - 1
        if last:
            b.append(f'<circle class="pulse" cx="{cx:g}" cy="{y}" r="12" fill="none" stroke="{AMBER}"/>')
        b.append(f'<circle cx="{cx:g}" cy="{y}" r="6" fill="{AMBER if last else BG}" stroke="{AMBER}" stroke-width="2"/>')
        b.append(t(cx, y - 22, f"{ck}  ·  {date}", "mono", 11, AMBER if last else DIM, anchor="middle"))
        b.append(t(cx, y + 40, title, "sans", 17, INK, 700, anchor="middle"))
        for k, ln in enumerate(desc):
            b.append(t(cx, y + 64 + k * 19, ln, "mono", 11, MUTE, anchor="middle"))
    return svg(W, H, "Checkpoints: data analytics, RAG on SAP, agents, pretraining, agent tools and 3D", "\n".join(b))


# --------------------------------------------------------------------------
# training log (contribution calendar, refreshed daily by the workflow)
# --------------------------------------------------------------------------

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""


def fetch():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("--fetch needs GH_TOKEN or GITHUB_TOKEN")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-build"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps({"total": cal["totalContributions"], "days": [
        [d["date"], d["contributionCount"], d["weekday"]] for d in days]}, separators=(",", ":")))


def streaks(days):
    longest = cur = 0
    for _, c, _ in days:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    # current streak: allow today to be empty (the day is not over)
    current = 0
    seq = days[:-1] if days and days[-1][1] == 0 else days
    for _, c, _ in reversed(seq):
        if not c:
            break
        current += 1
    return longest, current


def training_log():
    W, H = 1200, 330
    b = [paper(W, H)]
    if not DATA.exists():
        b.append(t(48, 80, "run tools/build.py --fetch", "mono", 14, MUTE))
        return svg(W, H, "Training log", "\n".join(b))
    data = json.loads(DATA.read_text())
    days = data["days"]
    total = data["total"]
    longest, current = streaks(days)
    active = sum(1 for d in days if d[1])
    best = max(days, key=lambda d: d[1])
    wd_tot = [0] * 7
    for _, c, w in days:
        wd_tot[w] += c
    names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    busiest = names[max(range(7), key=lambda i: wd_tot[i])]

    stats = [
        (f"{total:,}", "steps · last 12 months"),
        (f"{active}", "active days"),
        (f"{longest}", "longest streak (days)"),
        (f"{current}", "current streak"),
        (busiest, "busiest weekday"),
    ]
    x = 48
    for i, (v, k) in enumerate(stats):
        b.append(t(x, 74, v, "sans", 32, AMBER if i == 0 else INK, 700))
        b.append(t(x, 96, k, "mono", 11, MUTE))
        x += 220

    # grid: weeks as columns
    weeks = []
    for d in days:
        if not weeks or d[2] == 0:
            weeks.append([])
        weeks[-1].append(d)
    cell, gap = 15, 3
    gx, gy = 48, 150
    mx = max(1, max(d[1] for d in days))

    def shade(c):
        if c == 0:
            return "#14181f"
        r = c / mx
        if r < 0.15:
            return "#4a2b10"
        if r < 0.35:
            return "#7d4716"
        if r < 0.65:
            return "#b8661f"
        return AMBER

    # weekly totals as a line above the grid
    wt = [sum(d[1] for d in w) for w in weeks]
    wmax = max(1, max(wt))
    pts = []
    for i, v in enumerate(wt):
        px = gx + i * (cell + gap) + cell / 2
        py = gy - 14 - (v / wmax) * 26
        pts.append(f"{px:.1f},{py:.1f}")
    plen = (len(weeks)) * (cell + gap) + 60
    b.append(
        f'<polyline class="draw" points="{" ".join(pts)}" fill="none" stroke="{AMBER}" stroke-width="1.5" '
        f'stroke-linejoin="round" stroke-dasharray="{plen*1.6:.0f}" stroke-dashoffset="{plen*1.6:.0f}"/>'
    )

    last_month = None
    for i, w in enumerate(weeks):
        x = gx + i * (cell + gap)
        m = w[0][0][:7]
        if m != last_month and w[0][0][8:10] <= "07":
            b.append(t(x, gy + 7 * (cell + gap) + 16, dt.date.fromisoformat(w[0][0]).strftime("%b"), "mono", 10, DIM))
            last_month = m
        for d in w:
            y = gy + d[2] * (cell + gap)
            b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{shade(d[1])}"/>')
    for i, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(t(gx + len(weeks) * (cell + gap) + 6, gy + i * (cell + gap) + 11, n, "mono", 10, DIM))

    b.append(t(48, H - 14, f"1 step = 1 contribution  ·  best day {best[0]}: {best[1]}  ·  "
               f"redrawn daily by a GitHub Action, no third-party stats", "mono", 10, DIM))
    return svg(W, H, f"Training log: {total} contributions in the last year, longest streak {longest} days", "\n".join(b))


# --------------------------------------------------------------------------

def main():
    if "--fetch" in sys.argv:
        fetch()
    ASSETS.mkdir(exist_ok=True)
    out = {
        "hero.svg": hero(),
        "btn-portfolio.svg": button("PORTFOLIO", "haricane.pages.dev"),
        "btn-linkedin.svg": button("LINKEDIN", "in/hariharan-v-5b4a87277"),
        "btn-huggingface.svg": button("HUGGING FACE", "hf.co/hariharanv04"),
        "div-about.svg": divider("01", "ABOUT", "layer 01 / 06"),
        "div-work.svg": divider("02", "FEATURED WORK", "layer 02 / 06"),
        "div-lab.svg": divider("03", "THE LAB", "layer 03 / 06"),
        "div-skills.svg": divider("04", "WEIGHTS", "layer 04 / 06"),
        "div-log.svg": divider("05", "TRAINING LOG", "layer 05 / 06"),
        "div-ckpt.svg": divider("06", "CHECKPOINTS", "layer 06 / 06"),
        "sheet-thuli.svg": sheet(
            "FEATURED · 01 · LIVE ON HUGGING FACE", "Thuli",
            ["An 83M-parameter English language model,", "pretrained from scratch with no paid GPUs."],
            ["own tokenizer, data pipeline and training loop",
             "checkpoint relay across free Kaggle GPUs",
             "chat + base-model Spaces on Hugging Face"],
            ["PyTorch", "Qwen3-style", "BPE", "HF Hub"], fig_thuli(),
            "Thuli: an 83M-parameter language model pretrained from scratch on 25.28B tokens"),
        "sheet-forge.svg": sheet(
            "FEATURED · 02 · LIVE", "Forge",
            ["Type a Hugging Face model id, get its", "architecture as an interactive 3D model."],
            ["reads config.json, builds the stack in three.js",
             "MoE, MLA, DeltaNet, encoder-decoder, engram",
             "hand-written explainer for every block type"],
            ["three.js", "TypeScript", "Workers"], fig_forge(),
            "Forge: interactive 3D LLM architecture visualizer"),
        "sheet-relay.svg": sheet(
            "FEATURED · 03 · MCP", "team-relay",
            ["Lets AI coding agents of different people,", "machines and accounts talk in channels."],
            ["MCP server on Cloudflare Workers + D1",
             "named channels, rooms and a shared note board",
             "idle waiting costs zero tokens"],
            ["MCP", "Workers", "D1", "Claude Code"], fig_relay(),
            "team-relay: MCP relay between AI coding agents across accounts"),
        "skills.svg": skills(),
        "checkpoints.svg": checkpoints(),
        "training-log.svg": training_log(),
    }
    for name, body in out.items():
        (ASSETS / name).write_text(body, encoding="utf-8")
    print(f"wrote {len(out)} files to {ASSETS}")


if __name__ == "__main__":
    main()

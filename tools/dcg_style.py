"""Shared DCG drawings. See standard/README.md for the visual conventions.

Call defs(prefix) once per figure. Use the same page-unique prefix for edge
and legend. Signal state belongs to edges. The cell halo annotates an edit.
"""
import math

THUNK, CELL, SIGNALED, REPAIR = "#4488aa", "#55aa44", "#f06ecb", "#e6b775"
FORCE, PUT = "#0088aa", "#008877"
# Shaft width and space reserved for the heads, in SVG user units.
SIZES = {"get": (1.5, 9), "force": (3.4, 11), "put": (1.5, 19), "putForce": (6, 21)}
WORDS = {"get": "read a cell", "force": "demand a thunk",
         "put": "name a cell or thunk", "putForce": "name and demand a thunk"}


def _head(prefix, kind, signaled):
    blue, teal = (SIGNALED, SIGNALED) if signaled else (FORCE, PUT)
    name = f"{prefix}-{kind}" + ("-sig" if signaled else "")
    def filled(x, color):
        return f'<path d="M{x} 2 l9 5 -9 5 Z" fill="{color}"/>'

    shapes = ""
    if kind in ("put", "putForce"):
        shapes += filled(0, teal)
    if kind in ("force", "putForce"):
        x = 10 if kind == "putForce" else 1
        shapes += (f'<path d="M{x} 1.5 l10 5.5 -10 5.5 Z" fill="none" stroke="{blue}" '
                   'stroke-width="2" stroke-linejoin="round"/>')
    else:
        shapes += filled(10, teal) if kind == "put" else filled(0, blue)
    return (f'<marker id="{name}" refX="0" refY="7" markerWidth="22" markerHeight="14" '
            f'markerUnits="userSpaceOnUse" orient="auto">{shapes}</marker>')


def defs(p):
    return "<defs>" + "".join(_head(p, k, s) for s in (False, True) for k in SIZES) + "</defs>"


def edge(p, x1, y1, x2, y2, kind="get", state=None, dash=False, curve=0):
    signaled = state == "signaled"
    color = SIGNALED if signaled else PUT if kind == "put" else FORCE
    width, head = SIZES[kind]
    marker = f"{p}-{kind}" + ("-sig" if signaled else "")
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1
    cx = (x1 + x2) / 2 - dy / length * curve
    cy = (y1 + y2) / 2 + dx / length * curve
    # Stop at the marker base so the shaft never shows through a hollow head.
    angle = math.atan2(y2 - cy, x2 - cx)
    x2 -= head * math.cos(angle)
    y2 -= head * math.sin(angle)
    segment = f"Q{cx:.1f} {cy:.1f}" if curve else "L"
    d = f"M{x1:.1f} {y1:.1f} {segment} {x2:.1f} {y2:.1f}"
    da = ' stroke-dasharray="5 4"' if dash else ""
    path = f'<path d="{d}" fill="none"{da}'
    outer = f'{path} stroke="{color}" stroke-width="{width}" marker-end="url(#{marker})"/>'
    if kind == "putForce" and not signaled:
        return outer + f'{path} stroke="{PUT}" stroke-width="3"/>'
    return outer

HALO = ' style="paint-order:stroke;stroke:var(--paper,#fff);stroke-width:4px;stroke-linejoin:round"'

def _label(x, y, label, side, r, cls):
    if not label:
        return ""
    if side:
        return f'<text class="{cls}"{HALO} x="{x + r + 6:.1f}" y="{y + 4:.1f}">{label}</text>'
    return f'<text class="{cls}"{HALO} x="{x:.1f}" y="{y + r + 14:.1f}" text-anchor="middle">{label}</text>'

def thunk(x, y, label="", r=11, side=False, state=None, cls="small", tag=None):
    """a thunk: a blue circle; state "lazy" (made, not forced) dashed and hollow, "repair" ringed brown"""
    if state == "lazy":
        sh = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{THUNK}" stroke-width="2" stroke-dasharray="3 3"/>'
    else:
        sh = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{THUNK}"/><circle cx="{x - r * .3:.1f}" cy="{y - r * .3:.1f}" r="{r * .35:.1f}" fill="#fff" fill-opacity=".25"/>'
    if state == "repair":
        sh += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 4}" fill="none" stroke="{REPAIR}" stroke-width="2.4"/>'
    t = f'<text class="{cls}" x="{x:.1f}" y="{y + r + 27:.1f}" text-anchor="middle" font-style="italic">{tag}</text>' if tag else ""
    return sh + _label(x, y, label, side, r, cls) + t

def cell(x, y, label="", s=10, side=False, highlight_edit=False, cls="small"):
    sh = f'<rect x="{x - s:.1f}" y="{y - s:.1f}" width="{2 * s}" height="{2 * s}" fill="{CELL}"/>'
    if highlight_edit:
        sh += f'<rect x="{x - s - 4:.1f}" y="{y - s - 4:.1f}" width="{2 * s + 8}" height="{2 * s + 8}" fill="none" stroke="{SIGNALED}" stroke-width="2"/>'
    return sh + _label(x, y, label, side, s, cls)

def legend(p, x, y, kinds=("putForce", "force", "put", "get"), step=24, signaled=False, cells=True, cls="small"):
    """the key: each kind once, as its drawn arrow (Matthew, 2026-12-13: "the key doesn't need to repeat each arrow form
    twice"), then the node shapes"""
    o = []
    for i, k in enumerate(kinds):
        yy = y + i * step
        o.append(edge(p, x, yy, x + 44, yy, k) + f'<text class="{cls}" x="{x + 54}" y="{yy + 4}">{k} · {WORDS[k]}</text>')
    yy = y + len(kinds) * step
    if signaled:
        o.append(edge(p, x, yy, x + 44, yy, "get", "signaled") + f'<text class="{cls}" x="{x + 54}" y="{yy + 4}">signaled: what it saw may have changed</text>')
        yy += step
    o.append(thunk(x + 9, yy, "", r=8) + f'<text class="{cls}" x="{x + 22}" y="{yy + 4}">a thunk</text>')
    if cells:
        o.append(cell(x + 92, yy, "", s=7) + f'<text class="{cls}" x="{x + 104}" y="{yy + 4}">a cell</text>')
    return "".join(o)

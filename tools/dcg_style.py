"""DCG drawings in Replayground's visual vocabulary (fumola/replayground-www/index.template.html: COLOR, ACTION_TINT,
createActionMesh, ARROWS; Web Play copies it), flattened to 2D for the reports. Matthew, 2026-12-13: "it need not be 3d,
but the arrow color and arrow heads already are assigned ... we have an established visual vocabulary already".

- a thunk is a blue circle (◉; Replayground's orb 0x4488aa), a cell a green square (▣; its box 0x55aa44);
- get: a thin shaft, one head, blue 0x0088aa (───>); force: a thick shaft, one head, the same blue (═══▷);
- put: a thin shaft, two heads back to back, teal 0x008877 (───»); putForce: a thick shaft, two heads, grey 0xaaaaaa (══▷»);
- a signaled edge is magenta (#f06ecb), repair brown (#e6b775).

  defs(p)                                  the markers, once per figure (p: a prefix unique on the page)
  edge(p, x1, y1, x2, y2, kind, state)     an action edge from (x1, y1) to (x2, y2); state "signaled" turns it magenta
  thunk(x, y, label), cell(x, y, label)    a node, its label below (or beside, with side=True)
  legend(p, x, y, kinds)                   the kinds drawn, with their glyphs
"""
import math

COL = {"get": "#0088aa", "force": "#0088aa", "put": "#008877", "putForce": "#aaaaaa"}
THICK = {"force": True, "putForce": True}
DOUBLE = {"put": True, "putForce": True}
GLYPH = {"put": "───»", "get": "───>", "putForce": "══▷»", "force": "═══▷"}
WORDS = {"put": "put: a node made, named", "get": "get: a cell read", "force": "force: a thunk demanded",
         "putForce": "put, then force: the memo idiom"}
THUNK, CELL, SIGNALED, REPAIR = "#4488aa", "#55aa44", "#f06ecb", "#e6b775"

def _head(id_, col, double):
    # (one head, or two back to back: Replayground's put is a get's opposite, two cones)
    one = "M0 0 L9 4.5 L0 9 Z"
    two = "M0 0 L7 4.5 L0 9 Z M6 0 L13 4.5 L6 9 Z"
    w = 13 if double else 9
    return (f'<marker id="{id_}" viewBox="0 0 {w} 9" refX="{w}" refY="4.5" markerWidth="{w * .9:.1f}" markerHeight="8.1" '
            f'markerUnits="userSpaceOnUse" orient="auto"><path d="{two if double else one}" fill="{col}"/></marker>')

def defs(p):
    out = [_head(f"{p}-{k}", COL[k], DOUBLE.get(k, False)) for k in COL]
    out += [_head(f"{p}-{k}-sig", SIGNALED, DOUBLE.get(k, False)) for k in COL]
    return "<defs>" + "".join(out) + "</defs>"

def edge(p, x1, y1, x2, y2, kind="get", state=None, dash=False, curve=0):
    col = SIGNALED if state == "signaled" else COL[kind]
    w = 3.4 if THICK.get(kind) else 1.5
    mk = f"{p}-{kind}" + ("-sig" if state == "signaled" else "")
    if curve:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
        cx, cy = mx - dy / L * curve, my + dx / L * curve
        d = f"M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}"
    else:
        d = f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}"
    da = ' stroke-dasharray="5 4"' if dash else ""
    op = ' stroke-opacity=".75"' if THICK.get(kind) and state != "signaled" else ""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"{op}{da} marker-end="url(#{mk})"/>'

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

def cell(x, y, label="", s=10, side=False, state=None, cls="small"):
    sh = f'<rect x="{x - s:.1f}" y="{y - s:.1f}" width="{2 * s}" height="{2 * s}" fill="{CELL}"/>'
    if state == "changed":
        sh += f'<rect x="{x - s - 4:.1f}" y="{y - s - 4:.1f}" width="{2 * s + 8}" height="{2 * s + 8}" fill="none" stroke="{SIGNALED}" stroke-width="2"/>'
    return sh + _label(x, y, label, side, s, cls)

def legend(p, x, y, kinds=("putForce", "force", "put", "get"), step=24, signaled=False, cells=True, cls="small"):
    """the key: each kind once, as its drawn arrow (Matthew, 2026-12-13: "the key doesn't need to repeat each arrow form
    twice"), then the node shapes"""
    o = []
    for i, k in enumerate(kinds):
        yy = y + i * step
        o.append(edge(p, x, yy, x + 44, yy, k) + f'<text class="{cls}" x="{x + 54}" y="{yy + 4}">{WORDS[k]}</text>')
    yy = y + len(kinds) * step
    if signaled:
        o.append(edge(p, x, yy, x + 44, yy, "get", "signaled") + f'<text class="{cls}" x="{x + 54}" y="{yy + 4}">signaled: what it saw may have changed</text>')
        yy += step
    o.append(thunk(x + 9, yy, "", r=8) + f'<text class="{cls}" x="{x + 22}" y="{yy + 4}">a thunk</text>')
    if cells:
        o.append(cell(x + 92, yy, "", s=7) + f'<text class="{cls}" x="{x + 104}" y="{yy + 4}">a cell</text>')
    return "".join(o)

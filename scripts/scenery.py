"""Seasonal scenery for the ha-seasons themes: one SVG scene per period and mode.

A scene is composed on a 720 x 480 canvas and extended 360 units to the left, so a wide window
(16:9, 21:9) shows more landscape instead of cropping the top. It is anchored bottom-right
(`xMaxYMax slice`): on a phone the main subject, on the right, stays in view.

Each scene renders as one of three layers (`LAYER`):

- ``"base"``: the still scenery, without the elements that move;
- ``"motion"``: only the elements that move (falling leaves, snow, clouds, fireworks…), animated
  with SMIL (which browsers run inside background images). Kept small and separate, so the
  browser only redraws this light layer, not the whole landscape, at every frame;
- ``"all"``: everything, still — the Lite themes. Every moving element has a resting position
  of its own (a static ``transform``), which the stripped animation would otherwise provide.

Moving parts are wrapped with ``motion()``; they must be self-contained (no parent transform).
Large shapes a card may sit on are registered with ``big()`` for the readability check.
"""
from __future__ import annotations

import math
import random
import re
from decimal import Decimal

W, H = 720, 480
X0 = -360  # left edge: the scene is drawn from X0 to W
LAYER = "base"
_BIG: set[str] | None = None


# ----------------------------------------------------------------------------- helpers
def f(v: float) -> str:
    """Compact number: whole units from 100 up (no visible difference), one decimal below."""
    if abs(v) >= 100:
        return str(round(v))
    t = f"{v:.1f}"
    return t.removesuffix(".0")


def _n(v: float) -> str:
    """Whole units: dense geometry (leaves, distant trees) needs no sub-unit precision."""
    return str(round(v))


def big(color: str) -> str:
    """A color filling a large part of the scene: recorded for the readability check."""
    if _BIG is not None:
        _BIG.add(color)
    return color


def large_shapes(scene, dark: bool) -> list[str]:
    """The large colors a scene registers with big()."""
    global _BIG
    _BIG = set()
    try:
        scene(dark)
        return sorted(_BIG)
    finally:
        _BIG = None


def motion(s: str) -> str:
    return f"<!--m-->{s}<!--/m-->"


_SOFT = re.compile(r'<(circle|ellipse)\b([^>]*?) fill="(#[0-9a-fA-F]{3,6})" opacity="(0\.\d+)"')


def soften(body: str) -> str:
    """Real light and shade have no hard edge: every faint disc (a glow, a halo, a shadow on the
    ground — a circle or ellipse filled with one colour at a low opacity) gets a radial gradient
    that fades it out to nothing at its rim. One gradient per colour, shared by all its discs."""
    used: dict[str, str] = {}

    def swap(m: re.Match) -> str:
        tag, attrs, col, op = m.groups()
        size = re.search(r'\br[xy]?="([\d.]+)"', attrs)
        if float(op) > .3 or not size or float(size.group(1)) < 4:
            return m.group(0)
        gid = used.setdefault(col.lower(), f"soft{col[1:].lower()}")
        return f'<{tag}{attrs} fill="url(#{gid})" opacity="{min(1, float(op) * 2.2):.2f}"'

    body = _SOFT.sub(swap, body)
    if not used:
        return body
    grads = "".join(f'<radialGradient id="{gid}"><stop offset="0" stop-color="{c}"/><stop offset="0.45" stop-color="{c}" stop-opacity="0.55"/>'
                    f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for c, gid in used.items())
    return f"<defs>{grads}</defs>" + body


_CIRCLES = re.compile(r'<path d="((?:M-?[\d.]+ -?[\d.]+a([\d.]+) \2 0 1 0 [\d.]+ 0a\2 \2 0 1 0 -[\d.]+ 0)+)" fill="(#[0-9a-fA-F]{3,6})"( opacity="[\d.]+")?/>')
_CIRCLE = re.compile(r'M(-?[\d.]+) (-?[\d.]+)a([\d.]+) \3 0 1 0 ([\d.]+) 0a\3 \3 0 1 0 -\4 0')


def _num(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".") if v != int(v) else str(int(v))


_CIRCLE_EL = r'<circle cx="(-?[\d.]+)" cy="(-?[\d.]+)" r="([\d.]+)" fill="(#[0-9a-fA-F]{3,6})"(?: opacity="([\d.]+)")?/>'
_CIRCLE_RUN = re.compile(f"(?:{_CIRCLE_EL}){{2,}}")


def _merge_circles(run: str) -> str:
    """A run of loose circles that do not touch each other paints the same in any order: one dot
    path per colour, opacity and radius instead of one element per circle."""
    items = re.findall(_CIRCLE_EL, run)
    pts = [(float(x), float(y), float(r)) for x, y, r, _c, _o in items]
    for i, (x1, y1, r1) in enumerate(pts):
        for x2, y2, r2 in pts[i + 1:]:
            if (x1 - x2) ** 2 + (y1 - y2) ** 2 < (r1 + r2) ** 2:
                return run
    groups: dict[tuple[str, str, str], list[str]] = {}
    for x, y, r, c, o in items:
        groups.setdefault((c, o, r), []).append(f"M{x} {y}h0")
    return "".join(f'<path d="{"".join(d)}" stroke="{c}" stroke-width="{_num(2 * float(r))}" stroke-linecap="round"{f" opacity={chr(34)}{o}{chr(34)}" if o else ""}/>'
                   for (c, o, r), d in groups.items())


def dots(body: str) -> str:
    """Lossless compaction: a path made only of full circles (leaf clumps, blossoms, crowns,
    puffs) becomes zero-length strokes with round caps, one path per radius — `M495 171h0` draws
    the same disc as `M487 171a8 8 0 1 0 16 0a8 8 0 1 0 -16 0`, in a quarter of the bytes."""
    def swap(m: re.Match) -> str:
        d, col, op = m.group(1), m.group(3), m.group(4) or ""
        by_r: dict[str, list[str]] = {}
        for x, y, rr, w in _CIRCLE.findall(d):
            if float(w) != 2 * float(rr):
                return m.group(0)  # a rounded-off circle (chord ≠ diameter) is not exactly a disc: keep it
            by_r.setdefault(rr, []).append(f"M{_num(float(x) + float(rr))} {y}h0")
        return "".join(f'<path d="{"".join(pts)}" stroke="{col}" stroke-width="{_num(2 * float(rr))}" stroke-linecap="round"{op}/>'
                       for rr, pts in by_r.items())
    return _CIRCLE_RUN.sub(lambda m: _merge_circles(m.group(0)), _CIRCLES.sub(swap, body))


_PATH_TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d+\.?\d*|\.\d+)")
_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}



def _dec(v: Decimal) -> str:
    """Shortest exact text of a number: no trailing zeros, no leading zero (`.5`, `-.5`)."""
    t = format(v, "f")
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    if t in ("-0", ""):
        t = "0"
    if t.startswith("0."):
        t = t[1:]
    elif t.startswith("-0."):
        t = "-" + t[2:]
    return t


def _emit(nums: list[str], last: str) -> tuple[str, str]:
    """Numbers with the fewest separators after `last` (the previous number, "" after a letter):
    none before a minus sign, none before a dot when the previous number already has one."""
    out = ""
    for n in nums:
        if last and not (n[0] == "-" or (n[0] == "." and "." in last)):
            out += " "
        out += n
        last = n
    return out, last


def minify_path(d: str) -> str:
    """Rewrite a path with the same geometry in fewer bytes: each segment in absolute or relative
    form, whichever is shorter, repeated command letters dropped, minimal separators. Exact
    (decimal arithmetic): the shape does not move by a hair."""
    toks = _PATH_TOKEN.findall(d)
    if not toks or toks[0] not in "Mm" or "".join(toks).replace(" ", "") == "":
        return d
    cx = cy = sx = sy = Decimal(0)
    segs: list[tuple[str, list[str]]] = []
    i, cmd = 0, ""
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
        elif cmd in "Mm":
            cmd = "L" if cmd == "M" else "l"  # coordinates repeated after a move are line-tos
        elif not cmd:
            return d
        up, rel = cmd.upper(), cmd.islower()
        n = _ARGS[up]
        if up == "Z":
            segs.append(("z", []))
            cx, cy = sx, sy
            continue
        if i + n > len(toks) or any(t.isalpha() for t in toks[i:i + n]):
            return d  # unexpected shape: keep the original
        a = [Decimal(t) for t in toks[i:i + n]]
        i += n
        if up == "H":
            ab = [a[0] + cx if rel else a[0]]
            ra, nx, ny = [ab[0] - cx], ab[0], cy
        elif up == "V":
            ab = [a[0] + cy if rel else a[0]]
            ra, nx, ny = [ab[0] - cy], cx, ab[0]
        elif up == "A":
            ab = a[:5] + [a[5] + cx if rel else a[5], a[6] + cy if rel else a[6]]
            ra, nx, ny = ab[:5] + [ab[5] - cx, ab[6] - cy], ab[5], ab[6]
        else:
            ab = [v + (cx if k % 2 == 0 else cy) if rel else v for k, v in enumerate(a)]
            ra, nx, ny = [v - (cx if k % 2 == 0 else cy) for k, v in enumerate(ab)], ab[-2], ab[-1]
        sa, sr = [_dec(v) for v in ab], [_dec(v) for v in ra]
        first = not segs
        if not first and len(_emit(sr, "")[0]) < len(_emit(sa, "")[0]):
            segs.append((up.lower(), sr))
        else:
            segs.append((up, sa))
        cx, cy = nx, ny
        if up == "M":
            sx, sy = nx, ny
    text, implied, last = "", "", ""
    for c, nums in segs:
        if c == implied and nums:
            body, last = _emit(nums, last)
        else:
            body, last = _emit(nums, "")
            body = c + body
            if c == "z":
                last = ""
        text += body
        implied = {"M": "L", "m": "l"}.get(c, c)
    return text


_D_ATTR = re.compile(r' d="([^"]*)"')
_LONG_HEX = re.compile(r"#([0-9a-fA-F])\1([0-9a-fA-F])\2([0-9a-fA-F])\3\b")


_NUM_ATTR = re.compile(r' (x|y|cx|cy|r|rx|ry|width|height|stroke-width|opacity|fill-opacity|stroke-opacity|offset|stop-opacity)="(-?)0(\.\d+)"')


def compact(body: str) -> str:
    """Lossless byte savings over a whole scene: minified path data, numbers without their
    leading zero (`.5`), #rrggbb written #rgb when the digits pair up."""
    body = _D_ATTR.sub(lambda m: f' d="{minify_path(m.group(1))}"', body)
    body = _NUM_ATTR.sub(r' \1="\2\3"', body)
    return _LONG_HEX.sub(lambda m: "#" + m.group(1) + m.group(2) + m.group(3), body)


_ATTR = re.compile(r'\s([\w:-]+)="([^"]*)"')
_PAINT = ("fill", "fill-opacity", "fill-rule", "stroke", "stroke-width", "stroke-opacity", "stroke-linecap",
          "stroke-linejoin", "stroke-dasharray", "opacity")
_EL = re.compile(r'<(path|rect|circle|ellipse|use|line|polyline|polygon)((?:\s[\w:-]+="[^"]*")*)\s*/>')


def _class_name(i: int) -> str:
    digits = "abcdefghijklmnopqrstuvwxyz"
    name = ""
    while True:
        name = digits[i % 26] + name
        i = i // 26 - 1
        if i < 0:
            return name


def classes(body: str) -> tuple[str, str]:
    """Lossless compaction: a paint (fill, stroke, width, opacity…) worn by many shapes is written
    once, as a CSS class, instead of on each shape. Only shapes without children (no animation of
    their own) take part, and a shape keeps any attribute outside its class. Returns the
    stylesheet and the body."""
    combos: dict[tuple, int] = {}
    for m in _EL.finditer(body):
        paint = tuple((k, v) for k, v in _ATTR.findall(m.group(2)) if k in _PAINT)
        if paint:
            combos[paint] = combos.get(paint, 0) + 1
    names: dict[tuple, str] = {}
    for paint, n in sorted(combos.items(), key=lambda kv: -kv[1] * len("".join(f' {k}="{v}"' for k, v in kv[0]))):
        name = _class_name(len(names))
        text = "".join(f' {k}="{v}"' for k, v in paint)
        rule = "." + name + "{" + ";".join(f"{k}:{v}" for k, v in paint) + "}"
        if n * (len(text) - len(f' class="{name}"')) > len(rule):
            names[paint] = name

    def swap(m: re.Match) -> str:
        pairs = _ATTR.findall(m.group(2))
        paint = tuple((k, v) for k, v in pairs if k in _PAINT)
        name = names.get(paint)
        if not name:
            return m.group(0)
        rest = "".join(f' {k}="{v}"' for k, v in pairs if k not in _PAINT)
        return f'<{m.group(1)}{rest} class="{name}"/>'

    body = _EL.sub(swap, body)
    css = "".join("." + n + "{" + ";".join(f"{k}:{v}" for k, v in p) + "}" for p, n in names.items())
    return css, body


def _finish(head: str, body: str) -> str:
    css, body = classes(compact(dots(soften(body))))
    return head + (f"<style>{css}</style>" if css else "") + body + "</svg>"


RESET_HOOKS: list = []  # called before a scene renders (people.py clears its gradients)
DEF_HOOKS: list = []  # their results join the <defs> of every scene (the gradients of the figures)


def svg(inner: str, defs: str = "") -> str:
    defs += "".join(h() for h in DEF_HOOKS)
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X0} 0 {W - X0} {H}" preserveAspectRatio="xMaxYMax slice">'
            + (f"<defs>{defs}</defs>" if defs else ""))
    moving = re.compile(r"<!--m-->(.*?)<!--/m-->", re.DOTALL)
    if LAYER == "motion":
        parts = moving.findall(inner)
        return _finish(head, "".join(parts)) if parts else ""
    body = moving.sub("" if LAYER == "base" else r"\1", inner)
    body = re.sub(r"<animate(Transform)?\b[^>]*/>", "", body)
    return _finish(head, body)


def _pts(y: float, amp: float, n: int, seed: int) -> list[tuple[float, float]]:
    r = random.Random(seed)
    n = round(n * (W - X0) / W)
    return [(X0 - 40 + i * (W - X0 + 80) / n, y + r.uniform(-amp, amp)) for i in range(n + 1)]


def ridge(y: float, amp: float, n: int, seed: int) -> str:
    """Smooth hill line across the width (Catmull-Rom -> cubic), closed to the bottom."""
    pts = _pts(y, amp, n, seed)
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}"
    return d + f"V{H}H{X0 - 40}Z"


def ridge_y(y: float, amp: float, n: int, seed: int, x: float) -> float:
    pts = _pts(y, amp, n, seed)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:], strict=False):
        if x1 <= x <= x2:
            t = (x - x1) / (x2 - x1)
            t = t * t * (3 - 2 * t)
            return y1 + (y2 - y1) * t
    return y


def stars(n: int, seed: int, color: str, y_max: float = 300, twinkles=lambda x, y: True) -> str:
    """Star field over the whole width; one star in four twinkles (in the motion layer) where
    `twinkles(x, y)` allows it — away from shapes it would otherwise be drawn over."""
    r = random.Random(seed)
    still, lit = [], []
    for i in range(round(n * (W - X0) / W)):
        x, y, rad = r.uniform(X0, W), r.uniform(0, y_max), r.choice([0.6, 0.8, 1, 1.2, 1.6])
        dur, begin, op = r.uniform(1.6, 3.2), r.uniform(0, 3), r.uniform(0.5, 1)
        if i % 4 == 0 and twinkles(x, y):
            lit.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{rad}" opacity="{f(op)}">{twinkle(dur, begin, .2)}</circle>')
        else:
            still.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{rad}" opacity="{f(op)}"/>')
    return f'<g fill="{color}">{"".join(still)}</g>' + motion(f'<g fill="{color}">{"".join(lit)}</g>')


def moon(x: float, y: float, r: float, color: str, glow: str) -> str:
    g = f"mg{_n(x)}x{_n(y)}"  # a soft halo, not stacked discs
    return (f'<radialGradient id="{g}"><stop offset="0" stop-color="{glow}" stop-opacity="0.3"/><stop offset="0.45" stop-color="{glow}" stop-opacity="0.12"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient><circle cx="{x}" cy="{y}" r="{f(r * 2.6)}" fill="url(#{g})"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{big(color)}"/>'
            f'<circle cx="{f(x - r * .3)}" cy="{f(y - r * .2)}" r="{f(r * .18)}" fill="#000" opacity="0.05"/>'
            f'<circle cx="{f(x + r * .35)}" cy="{f(y + r * .3)}" r="{f(r * .12)}" fill="#000" opacity="0.05"/>')


def disc(cx: float, cy: float, r: float) -> str:
    """Path data of a disc, its radius rounded to a whole unit: an exact circle (two half-turn
    arcs across the diameter), which the build then writes as a round dot."""
    rr = max(1, round(r))
    return f"M{_n(cx - rr)} {_n(cy)}a{rr} {rr} 0 1 0 {2 * rr} 0a{rr} {rr} 0 1 0 {-2 * rr} 0"


def cloud(x: float, y: float, s: float, fill: str, op: float = 1, drift: float = 30, dur: float = 60) -> str:
    """A cumulus: rounded puffs heaped over a flat base, sunlit on top and greyer underneath (a
    vertical gradient), a few brighter puffs on the lit side. Kept below the dashboard header."""
    if y < 110:
        y += 55
    r = random.Random(f"{x}{y}{s}")
    w = 100
    puffs = [(-w * .42, -4, 16), (-w * .22, -14, 22), (0, -22, 28), (w * .22, -14, 23), (w * .4, -5, 17)]
    puffs += [(r.uniform(-w * .3, w * .3), r.uniform(-26, -8), r.uniform(12, 20)) for _ in range(3)]
    body = "".join(disc(px * s, py * s, pr * s) for px, py, pr in puffs)
    body += f"M{f(-w * .55 * s)} {f(-2 * s)}h{f(w * 1.1 * s)}q{f(8 * s)} {f(8 * s)} 0 {f(10 * s)}h{f(-w * 1.1 * s)}q{f(-8 * s)} {f(-2 * s)} 0 {f(-10 * s)}z"
    lit = "".join(disc((px - pr * .2) * s, (py - pr * .25) * s, pr * .55 * s) for px, py, pr in puffs[:4])
    g = f"cl{_n(x)}x{_n(y)}"
    under = _blend(fill, "#8a9ab0", .32)
    return motion(f'<g opacity="{op}" transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" '
                  f'values="{x} {y};{x + drift} {y};{x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
                  f'<linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{fill}"/><stop offset="0.6" stop-color="{fill}"/>'
                  f'<stop offset="1" stop-color="{under}"/></linearGradient>'
                  f'<path d="{body}" fill="url(#{g})"/><path d="{lit}" fill="#ffffff" opacity="0.35"/></g>')


def falling(shape: str, x: float, dx: float, dur: float, delay: float, spin: bool = True,
            y0: float = -30, y1: float = H + 30) -> str:
    rot = (f'<animateTransform attributeName="transform" type="rotate" values="0;360" '
           f'dur="{f(dur / 2)}s" repeatCount="indefinite"/>') if spin else ""
    k = (delay % dur) / dur
    sx, sy = x + dx * k, y0 + (y1 - y0) * k
    return motion(f'<g transform="translate({f(sx)} {f(sy)})"><animateTransform attributeName="transform" type="translate" '
                  f'values="{f(x)} {f(y0)};{f(x + dx * .5 + 12)} {f((y0 + y1) / 2)};{f(x + dx)} {f(y1)}" '
                  f'dur="{f(dur)}s" begin="-{f(delay)}s" repeatCount="indefinite"/>'
                  f'<g>{rot}{shape}</g></g>')


def twinkle(dur: float, delay: float, lo: float = 0.25) -> str:
    return (f'<animate attributeName="opacity" values="1;{lo};1" dur="{f(dur)}s" '
            f'begin="-{f(delay)}s" repeatCount="indefinite"/>')


def grass(seed, y0, y1, n, colors, h=(6, 14)) -> str:
    r = random.Random(seed)
    paths = {c: [] for c in colors}
    for _ in range(round(n * (W - X0) / W)):
        x, y = r.uniform(X0, W), r.uniform(y0, y1)
        hh, lean = r.uniform(*h), r.uniform(-4, 4)
        paths[r.choice(colors)].append(f"M{_n(x)} {_n(y)}q{_n(lean * .3)} {_n(-hh * .6)} {_n(lean)} {_n(-hh)}")
    return "".join(f'<path d="{"".join(d)}" stroke="{c}" stroke-width="1.6" stroke-linecap="round" fill="none"/>' for c, d in paths.items() if d)


def lin(id_, stops, x2=0, y2=1) -> str:
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{st}</linearGradient>'


def rad(id_, stops) -> str:
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{id_}">{st}</radialGradient>'


def _blend(c1, c2, t):
    c1, c2 = (("#" + "".join(ch * 2 for ch in c[1:])) if len(c) == 4 else c for c in (c1, c2))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b, strict=True))


# ----------------------------------------------------------------------------- trees
def tree(cx, base, height, bark, bark_hi, leaf_cols, seed, depth=6, leaves_per=12,
         leaf_rx=(3, 5), spread=0.9, trunk=.3, clump=19, leafless=False, hang=None, limbs_out=None):
    """Recursive tree: tapered limbs, leaf clumps lit from the top-left. Still: a swaying crown
    would make the browser redraw thousands of leaves at every frame.

    leaf_cols: [shadow, dark, mid, light, highlight]. `leafless` draws bare limbs only; `hang`, a
    list, receives the twig tips (to hang ornaments on); `limbs_out`, a list, receives every limb as
    (depth, x, y, x2, y2) (to anchor a cobweb in a fork).
    """
    r = random.Random(seed)
    limbs, tips, mids = [], [], []

    def branch(x, y, ang, length, width, d):
        bend = r.uniform(-.25, .25)
        x2 = x + math.cos(ang) * length
        y2 = y + math.sin(ang) * length
        mx = (x + x2) / 2 + math.cos(ang + math.pi / 2) * length * bend * .3
        my = (y + y2) / 2 + math.sin(ang + math.pi / 2) * length * bend * .3
        w2 = width * .66
        nx, ny = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
        shape = (f"M{_n(x + nx * width / 2)} {_n(y + ny * width / 2)}Q{_n(mx + nx * (width + w2) / 4)} {_n(my + ny * (width + w2) / 4)} "
                 f"{_n(x2 + nx * w2 / 2)} {_n(y2 + ny * w2 / 2)}L{_n(x2 - nx * w2 / 2)} {_n(y2 - ny * w2 / 2)}"
                 f"Q{_n(mx - nx * (width + w2) / 4)} {_n(my - ny * (width + w2) / 4)} {_n(x - nx * width / 2)} {_n(y - ny * width / 2)}Z")
        limbs.append((d, shape, (x, y, x2, y2, width, mx, my)))
        if d == 0:
            tips.append((x2, y2))
            return
        if d <= 3:
            mids.append(((x + x2) / 2, (y + y2) / 2))
            mids.append((x2, y2))
        n = 2 if r.random() < .85 else 3
        for k in range(n):
            da = (k - (n - 1) / 2) * r.uniform(.35, .6) * spread + r.uniform(-.15, .15)
            na = ang + da
            na += (-math.pi / 2 - na) * .14  # limbs reach upward
            branch(x2, y2, na, length * r.uniform(.68, .8), w2, d - 1)

    branch(cx, base, -math.pi / 2 + r.uniform(-.05, .05), height * trunk, height * .085, depth)

    pts = tips + mids
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ccx, ccy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    R = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 or 1

    out = [f'<ellipse cx="{f(cx)}" cy="{f(base + 2)}" rx="{f(R * .9)}" ry="{f(height * .03 + 3)}" fill="#000" opacity="0.13"/>']
    # limbs: thick ones as tapered shapes (one path), thin ones as one stroked path, a lit edge on the trunk
    thick, thin, hi = [], [], []
    for _d, shape, (x, y, x2, y2, w, mx, my) in sorted(limbs, key=lambda t: -t[0]):
        if w >= 4:
            thick.append(shape)
            if w > 7:
                hi.append(f"M{_n(x - w * .25)} {_n(y)}L{_n(x2 - w * .2)} {_n(y2)}")
        else:
            thin.append(f"M{_n(x)} {_n(y)}Q{_n(mx)} {_n(my)} {_n(x2)} {_n(y2)}")
    out.append(f'<path d="{"".join(thick)}" fill="{bark}"/>')
    if thin:
        out.append(f'<path d="{"".join(thin)}" stroke="{bark}" stroke-width="2.2" stroke-linecap="round" fill="none"/>')
    if hi:
        out.append(f'<path d="{"".join(hi)}" stroke="{bark_hi}" stroke-width="2" stroke-linecap="round" opacity="0.5"/>')
    if hang is not None:
        hang.extend(tips)
    if limbs_out is not None:
        limbs_out.extend((d, x, y, x2, y2) for d, _s, (x, y, x2, y2, *_r) in limbs)
    if leafless:
        return "".join(out)
    # inner mass, pulled inside the leaves so it never shows as an outline
    back = []
    for (x, y) in pts:
        bx, by = x + (ccx - x) * .35, y + (ccy - y) * .35
        back.append(f'<circle cx="{_n(bx + r.uniform(-3, 3))}" cy="{_n(by + r.uniform(0, 4))}" r="{_n(r.uniform(clump * .6, clump * .8))}"/>')
    out.append(f'<g fill="{leaf_cols[1]}">{"".join(back)}</g>')
    # leaves: short round-capped strokes, one path per shade
    groups = {1: [], 2: [], 3: [], 4: []}
    widths = {1: [], 2: [], 3: [], 4: []}
    last = {1: None, 2: None, 3: None, 4: None}  # pen position per shade: relative moves are shorter
    for (x, y) in pts:
        for _ in range(leaves_per):
            a, dist = r.uniform(0, 2 * math.pi), r.uniform(0, 1) ** .7 * clump
            lx, ly = round(x + math.cos(a) * dist), round(y + math.sin(a) * dist)
            light = (-(lx - ccx) * .55 - (ly - ccy) * .85) / R + r.uniform(-.35, .35)
            idx = 1 if light < -.45 else 2 if light < .15 else 3 if light < .65 else 4
            rx = r.uniform(*leaf_rx)
            ang = r.uniform(0, math.pi)
            dx, dy = round(math.cos(ang) * rx), round(math.sin(ang) * rx)
            move = f"M{lx} {ly}" if last[idx] is None else f"m{lx - last[idx][0]} {ly - last[idx][1]}"
            groups[idx].append(f"{move}l{dx} {dy}")
            last[idx] = (lx + dx, ly + dy)
            widths[idx].append(rx)
    for idx in (1, 2, 3, 4):
        if groups[idx]:
            w = sum(widths[idx]) / len(widths[idx]) * 1.75
            out.append(f'<path d="{"".join(groups[idx])}" stroke="{leaf_cols[idx]}" stroke-width="{f(w)}" stroke-linecap="round"/>')
    return "".join(out)


def conifer(x, y, h, c, snow=None, r=None, parts=None):
    """Narrow spruce with jagged sides. With `parts` (color -> path data), the shapes are
    collected there instead, so a forest is drawn with one path per color."""
    w = h * .36
    n = max(3, int(h / 8))
    left, right = [], []
    for i in range(1, n + 1):
        t = i / n
        yy = y - h + h * t
        ww = w / 2 * t
        jag = r.uniform(.8, 1.15) if r else 1
        right += [(x + ww * jag, yy), (x + ww * .55, yy - h / n * .25)]
        left = [(x - ww * .55, yy - h / n * .25), (x - ww * jag, yy)] + left
    outline = [(round(px), round(py)) for px, py in [(x, y - h), *right, (x + w * .08, y), (x - w * .08, y), *left]]
    d = f"M{outline[0][0]} {outline[0][1]}l" + " ".join(f"{bx - ax} {by - ay}" for (ax, ay), (bx, by) in zip(outline, outline[1:], strict=False)) + "z"
    caps = []
    if snow:
        ww = w / 2
        caps.append(f"M{_n(x - ww * .9)} {_n(y - 1)}Q{_n(x)} {_n(y - h / n * 1.2)} {_n(x + ww * .9)} {_n(y - 1)}Q{_n(x)} {_n(y - h / n * .5)} {_n(x - ww * .9)} {_n(y - 1)}Z")
        caps.append(f"M{_n(x)} {_n(y - h)}l{_n(w * .12)} {_n(h * .14)}h{_n(-w * .24)}z")
    if parts is not None:
        parts.setdefault(c, []).append(d)
        if caps:
            parts.setdefault(snow, []).extend(caps)
        return ""
    s = f'<path d="{d}" fill="{c}"/>'
    if caps:
        s += f'<path d="{"".join(caps)}" fill="{snow}"/>'
    return s


def treeline(yfn, x0, x1, cols, seed, hmin=10, hmax=22, kind="broad", conifer_share=0.0,
             accent=None, accent_share=0.0, haze=None, haze_t=0.0, snow=None, hi_t=0.25):
    """Distant forest edge: dense overlapping crowns, lit from the top-left, hazier with distance."""
    r = random.Random(seed)
    if haze:
        cols = [_blend(c, haze, haze_t) for c in cols]
        if accent:
            accent = [_blend(c, haze, haze_t) for c in accent]
    out, firs = [], {}
    # base band so the forest reads as a continuous mass
    pts = [(x, yfn(x)) for x in range(int(x0), int(x1) + 1, 8)]
    band = ("M" + " ".join(f"{_n(px)} {_n(py - hmin * .45)}" for px, py in pts) + " "
            + " ".join(f"{_n(px)} {_n(py + 3)}" for px, py in reversed(pts)) + "Z")
    out.append(f'<path d="{band}" fill="{cols[0]}"/>')
    crowns, lights, shades = {}, {}, {}  # color -> path data: one path per color keeps the file small
    x = x0
    while x <= x1:
        y = yfn(x) + 2
        h = r.uniform(hmin, hmax)
        if kind == "conifer" or r.random() < conifer_share:
            conifer(x, y, h * 1.25, r.choice(cols), snow, r, firs)
            x += r.uniform(6, 10)
            continue
        base = r.choice(accent if (accent and r.random() < accent_share) else cols)
        w = h * r.uniform(.7, 1.0)
        blobs = [(x + r.uniform(-w * .45, w * .45), y - h * r.uniform(.35, .75), w * r.uniform(.25, .38)) for _ in range(r.randint(4, 6))]
        crowns.setdefault(base, []).extend(disc(bx, by, br) for bx, by, br in blobs)
        bx, by, br = min(blobs, key=lambda b: b[1])
        hr = br * .55
        lights.setdefault(_blend(base, "#ffffff", hi_t), []).append(disc(bx - br * .3, by - br * .25, hr))
        shades.setdefault(_blend(base, "#000000", .25), []).append(
            f"M{_n(x - w * .45)} {_n(y - h * .25)}Q{_n(x)} {_n(y - h * .05)} {_n(x + w * .5)} {_n(y - h * .35)}L{_n(x + w * .5)} {_n(y)}L{_n(x - w * .45)} {_n(y)}Z")
        x += w * r.uniform(.45, .7)
    out += [f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in firs.items() if c != snow]
    if snow and snow in firs:
        out.append(f'<path d="{"".join(firs[snow])}" fill="{snow}"/>')
    out += [f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in crowns.items()]
    out += [f'<path d="{"".join(d)}" fill="{c}" opacity="0.35"/>' for c, d in shades.items()]
    out += [f'<path d="{"".join(d)}" fill="{c}" opacity="0.55"/>' for c, d in lights.items()]
    return "".join(out)


# ----------------------------------------------------------------------------- spring, Easter
def grove(yfn, x0, x1, dark: bool, sky: str, seed: int, palette: dict | None = None) -> str:
    """A row of distinct spring trees on a far hill: round crowns lit from the top-left, slim poplars
    and trees in white or pink blossom. One path per color keeps the file small."""
    r = random.Random(seed)
    if dark:
        green, lit, shade, trunk = ["#26472f", "#2c5236", "#22402b"], "#36603f", "#1a3322", "#2a2420"
        bloom = [("#8a8270", "#a29a86"), ("#7a5a68", "#94707e")]
    else:
        green, lit, shade, trunk = ["#7cb85e", "#88c26a", "#6fae55"], "#a6d688", "#5a9646", "#7a5a44"
        bloom = [("#f4efe2", "#ffffff"), ("#f2bccf", "#fad6e2")]
    if palette:
        green, lit, shade, trunk, bloom = palette["green"], palette["lit"], palette["shade"], palette["trunk"], palette["bloom"]
    hz = .3 if not dark else .2
    green = [_blend(c, sky, hz) for c in green]
    lit, shade, trunk = _blend(lit, sky, hz), _blend(shade, sky, hz), _blend(trunk, sky, hz)
    bloom = [(_blend(a, sky, hz * .5), _blend(b, sky, hz * .5)) for a, b in bloom]
    paths: dict[str, list[str]] = {}
    trunks, shadows = [], []

    def blob(c: str, cx: float, cy: float, rr: float) -> None:
        paths.setdefault(c, []).append(disc(cx, cy, rr))

    x = x0
    while x <= x1:
        base = yfn(x) + 3
        h = r.uniform(18, 34)
        kind = r.random()
        shadows.append(f"M{f(x - h * .3)} {f(base)}a{f(h * .3)} {f(h * .05)} 0 1 0 {f(h * .6)} 0a{f(h * .3)} {f(h * .05)} 0 1 0 {f(-h * .6)} 0")
        if kind < .18:  # poplar
            trunks.append(f"M{f(x - .8)} {f(base)}h1.6v{f(-h * .25)}h-1.6z")
            c = r.choice(green)
            paths.setdefault(c, []).append(f"M{f(x)} {f(base - h * 1.15)}C{f(x + h * .2)} {f(base - h * .8)} {f(x + h * .17)} {f(base - h * .3)} {f(x)} {f(base - h * .18)}"
                                           f"C{f(x - h * .17)} {f(base - h * .3)} {f(x - h * .2)} {f(base - h * .8)} {f(x)} {f(base - h * 1.15)}Z")
            paths.setdefault(lit, []).append(f"M{f(x - h * .04)} {f(base - h * 1.05)}C{f(x - h * .14)} {f(base - h * .8)} {f(x - h * .13)} {f(base - h * .45)} {f(x - h * .06)} {f(base - h * .3)}"
                                             f"C{f(x - h * .02)} {f(base - h * .55)} {f(x - h * .02)} {f(base - h * .85)} {f(x - h * .04)} {f(base - h * 1.05)}Z")
            x += r.uniform(9, 14)
            continue
        R = h * .32
        cx, cy = x, base - h * .66
        trunks.append(f"M{f(x - 1.3)} {f(base)}l.4 {f(-h * .5)}h1.8l.4 {f(h * .5)}z"
                      f"M{f(x)} {f(base - h * .38)}l{f(-R * .45)} {f(-R * .5)}M{f(x)} {f(base - h * .42)}l{f(R * .4)} {f(-R * .55)}")
        if kind < .4:  # in blossom
            body, top = r.choice(bloom)
            base_c, lit_c = body, top
        else:
            base_c, lit_c = r.choice(green), lit
        blob(shade, cx + R * .18, cy + R * .2, R * .95)
        for dx, dy, k in [(-.55, .2, .7), (.55, .22, .68), (0, -.05, .85), (-.25, -.45, .62), (.3, -.38, .6)]:
            blob(base_c, cx + dx * R, cy + dy * R, R * k)
        blob(lit_c, cx - R * .32, cy - R * .38, R * .42)
        blob(lit_c, cx + R * .05, cy - R * .55, R * .28)
        x += r.uniform(14, 24)
    out = [f'<path d="{"".join(shadows)}" fill="#000" opacity="0.08"/>',
           f'<path d="{"".join(trunks)}" fill="{trunk}" stroke="{trunk}" stroke-width="1.2" stroke-linecap="round"/>']
    order = [shade] + [c for c in paths if c not in (shade, lit) and c not in {b for _, b in bloom}] + [lit] + [b for _, b in bloom]
    out += [f'<path d="{"".join(paths[c])}" fill="{c}"/>' for c in order if c in paths]
    return "".join(out)


def spring_flower(x: float, y: float, s: float, r: random.Random, dark: bool) -> str:
    """One Easter meadow flower: a nodding daffodil (petal star and frilled trumpet), a tulip cup,
    or a tuft of primroses — each with its strap leaves."""
    stem, leaf = ("#4a9a3e", "#5aac4a") if not dark else ("#2e5a30", "#356836")
    kind, lean, side = r.random(), r.uniform(-2, 2) * s, r.choice((-1, 1))
    if kind > .8:  # primroses: low rosette, three five-petalled flowers
        col, eye = r.choice([("#fff2a0", "#f2a516"), ("#f6b8d0", "#ffd84a"), ("#c8a8ec", "#ffd84a")]) if not dark \
            else r.choice([("#bfb478", "#a8782a"), ("#a8788c", "#c4a040"), ("#8a76a8", "#c4a040")])
        out = [f'<path d="M{f(x)} {f(y)}q{f(-9 * s)} {f(-2 * s)} {f(-10 * s)} {f(-7 * s)}q{f(5 * s)} 0 {f(10 * s)} {f(7 * s)}'
               f'q{f(9 * s)} {f(-2 * s)} {f(10 * s)} {f(-7 * s)}q{f(-5 * s)} 0 {f(-10 * s)} {f(7 * s)}z" fill="{leaf}"/>']
        for dx, dy in [(-4, -6), (3.5, -7), (0, -10)]:
            cx, cy = x + dx * s, y + dy * s
            pet = "".join(f'<circle cx="{f(cx + math.cos(a) * 1.9 * s)}" cy="{f(cy + math.sin(a) * 1.9 * s)}" r="{f(1.6 * s)}"/>'
                          for a in [k * 2 * math.pi / 5 - math.pi / 2 for k in range(5)])
            out.append(f'<g fill="{col}">{pet}</g><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(.9 * s)}" fill="{eye}"/>')
        return "".join(out)
    hx, hy = x + lean, y - 19 * s
    out = [f'<path d="M{f(x)} {f(y)}c{f(-6 * s)} {f(-6 * s)} {f(-7 * s)} {f(-14 * s)} {f(-4 * s)} {f(-20 * s)}c{f(0)} {f(7 * s)} {f(2 * s)} {f(13 * s)} {f(5 * s)} {f(20 * s)}z'
           f'M{f(x)} {f(y)}c{f(5 * s)} {f(-5 * s)} {f(6 * s)} {f(-10 * s)} {f(4 * s)} {f(-15 * s)}c{f(1 * s)} {f(6 * s)} {f(-1 * s)} {f(10 * s)} {f(-3 * s)} {f(15 * s)}z" fill="{leaf}"/>',
           f'<path d="M{f(x)} {f(y)}Q{f(x + lean * .2)} {f(y - 10 * s)} {f(hx)} {f(hy)}" stroke="{stem}" stroke-width="{f(1.3 * s)}" fill="none"/>']
    if kind < .5:  # daffodil, nodding to one side
        petal, cup, rim = (("#fff6b8", "#f7b52c", "#e8891a") if r.random() < .75 else ("#ffffff", "#f7c84a", "#ec9a2a")) if not dark \
            else ("#cfc48a", "#b88a30", "#a06a1e")
        cx, cy = hx + side * 1.2 * s, hy + 1 * s
        d = f"M{f(cx)} {f(cy)}"
        for k in range(6):
            a = k * math.pi / 3 + .3
            tx, ty = cx + math.cos(a) * 5.4 * s * .8, cy + math.sin(a) * 5.4 * s
            l1 = (cx + math.cos(a - .62) * 5 * s * .8, cy + math.sin(a - .62) * 5 * s)
            l2 = (cx + math.cos(a + .62) * 5 * s * .8, cy + math.sin(a + .62) * 5 * s)
            d += f"Q{f(l1[0])} {f(l1[1])} {f(tx)} {f(ty)}Q{f(l2[0])} {f(l2[1])} {f(cx)} {f(cy)}"
        ex = cx + side * 5 * s
        out.append(f'<path d="{d}" fill="{petal}" stroke="{_blend(petal, "#000000", .12)}" stroke-width="{f(.3 * s)}"/>'
                   f'<path d="M{f(cx)} {f(cy - 1.5 * s)}L{f(ex)} {f(cy - 2.6 * s)}L{f(ex)} {f(cy + 2.6 * s)}L{f(cx)} {f(cy + 1.5 * s)}Z" fill="{cup}"/>'
                   f'<ellipse cx="{f(ex)}" cy="{f(cy)}" rx="{f(1 * s)}" ry="{f(3 * s)}" fill="{rim}"/>'
                   f'<path d="M{f(ex)} {f(cy - 3 * s)}l{f(side * .8 * s)} {f(1 * s)}l{f(-side * .6 * s)} {f(1 * s)}l{f(side * .8 * s)} {f(1 * s)}l{f(-side * .6 * s)} {f(1 * s)}l{f(side * .8 * s)} {f(1 * s)}"'
                   f' stroke="{rim}" stroke-width="{f(.5 * s)}" fill="none"/>')
        return "".join(out)
    # tulip: a closed cup of three petals with a lit edge
    c1 = r.choice(["#e5484f", "#f589b4", "#f6b731", "#a56ad6", "#ffffff"] if not dark else ["#a8434b", "#b5708f", "#c4973a", "#7f58a8", "#d8d2dc"])
    c2 = _blend(c1, "#000000", .2)
    out.append(f'<g transform="translate({f(hx)} {f(hy + 1 * s)}) scale({f(s)})">'
               f'<path d="M-3.4 0C-3.8 -4 -3.2 -7.6 -1.7 -9.2L-.6 -6.6L0 -9.8L.8 -6.6L1.9 -9.2C3.4 -7.6 3.8 -4 3.4 0C1.7 1.9 -1.7 1.9 -3.4 0Z" fill="{c1}"/>'
               f'<path d="M-1.1 -.2C-1.7 -4 -.8 -8 0 -9.8C.8 -8 1.7 -4 1.1 -.2Z" fill="{c2}"/>'
               f'<path d="M-2.6 -1C-3 -4 -2.6 -6.6 -1.8 -8" stroke="#fff" stroke-opacity=".45" stroke-width=".6" fill="none"/></g>')
    return "".join(out)


def crown_tree(x: float, base: float, h: float, bark: str, tones: list[tuple[str, str, str]], dots: str, seed: int) -> str:
    """A broad tree: gnarled bare limbs carrying separate clouds of foliage or blossom, each shaded
    below and lit from the top-left (tones: (shade, body, lit) picked per cloud), sprinkled with
    single leaves or flowers, the sky showing between them."""
    tips: list[tuple[float, float]] = []
    limbs: list[tuple[int, float, float, float, float]] = []
    out = [tree(x, base, h, bark, _blend(bark, "#ffffff", .15), [bark] * 5, seed, depth=6, spread=1.25, trunk=.3,
                leafless=True, hang=tips, limbs_out=limbs)]
    r = random.Random(seed)
    spots = tips[::2] + [(x2, y2) for d, _x, _y, x2, y2 in limbs if d in (1, 2)]
    groups: dict[str, list[str]] = {}

    def blob(c: str, cx: float, cy: float, rr: float) -> None:
        groups.setdefault(c, []).append(disc(cx, cy, rr))

    flowers = []
    layers: list[list[tuple[str, float, float, float]]] = [[], [], []]
    for (cx, cy) in spots:
        shade, body, lit = r.choice(tones)
        rr = r.uniform(8, 13)
        layers[0].append((shade, cx + 2, cy + 3, rr))
        for _ in range(3):
            layers[1].append((body, cx + r.uniform(-rr * .6, rr * .6), cy + r.uniform(-rr * .5, rr * .3), rr * r.uniform(.6, .8)))
        layers[2].append((lit, cx - rr * .35, cy - rr * .4, rr * .45))
        for _ in range(3):
            fx, fy = cx + r.uniform(-rr, rr * .6), cy + r.uniform(-rr, rr * .2)
            flowers.append(f"M{_n(fx - 1)} {_n(fy)}a1 1 0 1 0 2 0a1 1 0 1 0 -2 0")
    for layer in layers:  # all shadows, then all bodies, then all highlights
        order = []
        for c, cx, cy, rr in layer:
            blob(c, cx, cy, rr)
            if c not in order:
                order.append(c)
        out += [f'<path d="{"".join(groups.pop(c))}" fill="{c}"/>' for c in order]
    out.append(f'<path d="{"".join(flowers)}" fill="{dots}" opacity="0.9"/>')
    return "".join(out)


def cherry(x: float, base: float, h: float, dark: bool, seed: int) -> str:
    """A cherry tree in full bloom."""
    if dark:
        return crown_tree(x, base, h, "#3e2a22", [("#6e3a52", "#8c4a68", "#b0607f")], "#d895af", seed)
    return crown_tree(x, base, h, "#5e3e2e", [("#e389ad", "#f3a9c3", "#fbd3e1")], "#ffffff", seed)


def spring(dark: bool, easter: bool = False) -> str:
    if dark:
        far, mid, near, near_hi = "#1d3a3a", "#21412f", "#284d31", "#2f5a38"
        blossoms = ["#b0607f", "#c97a98", "#9a4f6d", "#d895af"]
        grassc = ["#3b6a3e", "#2f5734", "#467a46"]
    else:
        far, mid, near, near_hi = "#b9d9cf", "#a3d394", "#7fbe69", "#95cc7c"
        blossoms = ["#f8cddc", "#f3a9c3", "#ec8db1", "#fde6ee"]
        grassc = ["#5fa34d", "#4c8f3e", "#79b85e"]
    p = []
    low = 90 if easter else 0  # at Easter the sky holds the bells: bring it below the dashboard header
    if dark:
        p.append(stars(60, 11, "#ffffff", 260))
        p.append(moon(560, 70 + low, 22, "#f6ecc8", "#f6ecc8"))
    else:
        p.append(cloud(-220, 50 + low, .8, "#ffffff", .85, 40, 75))
        p.append(cloud(110, 70 + low, 1.0, "#ffffff", .9, 40, 70))
        p.append(cloud(330, 40 + low, .7, "#ffffff", .8, -30, 80))
        p.append(cloud(640, 60 + low, .8, "#ffffff", .85, -25, 65))
    # hills, with the forest edge on the middle one
    p.append(f'<path d="{ridge(300, 18, 6, 3)}" fill="{big(far)}"/>')
    mid_line = (330, 16, 5, 4)
    p.append(f'<path d="{ridge(*mid_line)}" fill="{big(mid)}"/>')
    sky = "#d8ecf2" if not dark else "#0f1d2a"
    p.append(grove(lambda x: ridge_y(*mid_line, x), X0, 330, dark, sky, 6))
    p.append(grove(lambda x: ridge_y(*mid_line, x) + 4, 650, 730, dark, sky, 7))
    p.append(f'<path d="{ridge(378, 12, 5, 9)}" fill="{big(near)}"/>')
    p.append(f'<path d="{ridge(392, 10, 6, 10)}" fill="{near_hi}" opacity="0.6"/>')
    p.append(f'<path d="M300 480C330 440 380 410 470 392L500 392C440 414 400 446 390 480Z" fill="{"#d9c9a0" if not dark else "#4a4535"}" opacity="0.8"/>')
    if not easter:
        p.append(cherry(604, 404, 270, dark, 21))
        r = random.Random(31)
        petal = f'<ellipse cx="0" cy="0" rx="4" ry="2.4" fill="{blossoms[1]}"/>'
        p.append("".join(falling(petal, r.uniform(440, 720), r.uniform(-160, -40), r.uniform(9, 14), r.uniform(0, 14)) for _ in range(14)))
    # a meadow of daffodils, tulips and primroses
    r = random.Random(41)
    fl = []
    for _ in range(64):
        x, y = r.uniform(X0, W), r.uniform(408, 474)
        if 300 < x < 470 and y < 440:
            continue
        fl.append(spring_flower(x, y, .6 + (y - 400) / 90, r, dark))
    p.append(grass(43, 400, 480, 150, grassc))
    p.append('<g stroke-linecap="round">' + "".join(fl) + "</g>")
    # fireflies (night), butterflies (day)
    if dark:
        r = random.Random(51)
        for _ in range(16):
            x, y = r.uniform(300, 720), r.uniform(280, 440)
            p.append(motion(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{f(r.uniform(-14, 14))} {f(r.uniform(-10, 10))};0 0" '
                            f'dur="{f(r.uniform(4, 7))}s" repeatCount="indefinite"/>'
                            f'<circle cx="{f(x)}" cy="{f(y)}" r="5" fill="#e8f58a" opacity="0.18">{twinkle(r.uniform(1.5, 3), r.uniform(0, 3), .05)}</circle>'
                            f'<circle cx="{f(x)}" cy="{f(y)}" r="1.6" fill="#f2ff9e">{twinkle(r.uniform(1.5, 3), r.uniform(0, 3), .1)}</circle></g>'))
    elif not easter:
        for (x, y, c, dur) in [(470, 300, "#f6a623", 9), (380, 340, "#6aa7e8", 11)]:
            def wing(side, c=c):
                return (f'<ellipse cx="{side * 4}" cy="0" rx="6" ry="4" fill="{c}"><animate attributeName="rx" values="6;1.5;6" dur="0.35s" repeatCount="indefinite"/>'
                                 f'<animate attributeName="cx" values="{side * 4};{side};{side * 4}" dur="0.35s" repeatCount="indefinite"/></ellipse>')

            p.append(motion(f'<g transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" '
                            f'values="{x} {y};{x - 40} {y - 30};{x + 20} {y - 50};{x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
                            f'{wing(-1)}{wing(1)}<rect x="-0.8" y="-4" width="1.6" height="8" rx="0.8" fill="#3a2a20"/></g>'))
    if easter:
        p.append(easter_layer(dark))
    return svg("".join(p))


def bunny(x, y, s, dark, uid):
    """A brown rabbit sitting in profile, facing right; its front ear twitches (motion layer)."""
    if dark:
        fur, shade, light, ear_in, tail, eye = "#8c7765", "#6a5748", "#b9a58f", "#b88686", "#d9d2c8", "#140e0c"
    else:
        fur, shade, light, ear_in, tail, eye = "#c8a582", "#a2805f", "#efdcc4", "#efb3b3", "#ffffff", "#2a1d18"
    g = f"bun{uid}"
    F = f"url(#{g})"
    body = (f'<radialGradient id="{g}" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="{light}"/>'
            f'<stop offset="0.55" stop-color="{fur}"/><stop offset="1" stop-color="{shade}"/></radialGradient>'
            '<ellipse cx="0" cy="2" rx="60" ry="7" fill="#000" opacity="0.14"/>'
            f'<circle cx="-50" cy="-26" r="11" fill="{tail}"/><circle cx="-56" cy="-30" r="7" fill="{tail}"/><circle cx="-46" cy="-34" r="7" fill="{tail}"/>'
            f'<path d="M-46 0C-62 -12 -58 -52 -30 -62C-8 -70 14 -62 22 -46C30 -30 32 -12 26 0Z" fill="{F}"/>'
            f'<path d="M-44 -12C-40 -34 -14 -40 -4 -20" stroke="{shade}" stroke-width="3" fill="none" opacity="0.35" stroke-linecap="round"/>'
            f'<ellipse cx="-14" cy="-3" rx="24" ry="5.5" fill="{fur}"/><ellipse cx="-4" cy="-2" rx="12" ry="3.4" fill="{light}" opacity="0.6"/>'
            f'<path d="M8 -46C24 -40 30 -20 26 0L12 0C14 -16 8 -30 2 -40Z" fill="{light}" opacity="0.85"/>'
            f'<ellipse cx="24" cy="-3" rx="8" ry="4" fill="{fur}"/><ellipse cx="14" cy="-2.5" rx="7" ry="3.6" fill="{light}"/>'
            f'<path d="M18 -80C8 -108 4 -134 12 -138C22 -140 30 -110 28 -84Z" fill="{shade}"/>'
            f'<path d="M10 -58C6 -80 28 -94 46 -86C58 -80 64 -66 56 -56C48 -48 24 -44 10 -58Z" fill="{F}"/>'
            f'<ellipse cx="44" cy="-60" rx="11" ry="8" fill="{light}" opacity="0.8"/>'
            f'<ellipse cx="44" cy="-73" rx="6" ry="6.4" fill="{light}" opacity="0.7"/>'
            f'<ellipse cx="44.5" cy="-73" rx="4.2" ry="4.8" fill="{eye}"/>'
            '<circle cx="46" cy="-74.6" r="1.4" fill="#fff"/><circle cx="43.4" cy="-71" r="0.7" fill="#fff" opacity="0.6"/>'
            '<path d="M57 -64q2 -2 3 0q0 2 -1.5 3q-1.5 -1 -1.5 -3z" fill="#d98a8a"/>'
            f'<path d="M58.5 -61v3q-2 2 -4 1" stroke="{shade}" stroke-width="1" fill="none"/>'
            f'<path d="M56 -62l16 -4M56 -61l17 1M55 -60l14 5M54 -63l12 -8" stroke="{shade}" stroke-width="0.6" opacity="0.7"/>'
            # fur: tufts on the cheek and chest, strokes along the back, toes, a blush, fluff on the tail
            f'<path d="M24 -56q2 5 6 4q1 4 6 3q2 3 6 0q3 2 6 -2q-10 -4 -24 -5z" fill="{light}" opacity="0.9"/>'
            f'<path d="M6 -44q-3 4 0 6q-3 3 0 6q-2 4 2 5q4 -8 0 -17z" fill="{light}" opacity="0.9"/>'
            f'<path d="M-36 -50q3 -2 6 -1M-26 -58q3 -2 6 -1M-14 -62q3 -2 6 -1M-44 -36q2 -3 5 -3M-48 -22q2 -3 5 -3M-2 -60q3 -1 6 0" stroke="{shade}" stroke-width="1.1" fill="none" opacity="0.45" stroke-linecap="round"/>'
            f'<path d="M26 -1v-3M29 -1.5v-3M16 -1v-3M19 -1v-3M-4 -1v-3M-8 -1v-3" stroke="{shade}" stroke-width="0.8" opacity="0.6" stroke-linecap="round"/>'
            '<ellipse cx="50" cy="-60" rx="4.5" ry="3" fill="#f08a9a" opacity="0.3"/>'
            f'<path d="M-58 -28l3 1M-52 -36l2 2M-44 -32l-1 3M-56 -22l3 -1" stroke="{shade}" stroke-width="0.7" opacity="0.35"/>'
            '<path d="M41.5 -76.5q3 -2 6.5 0" stroke="#fff" stroke-width="0.6" fill="none" opacity="0.5"/>')
    ear = ('<g><animateTransform attributeName="transform" type="rotate" values="0 34 -84;-6 34 -84;0 34 -84;0 34 -84" '
           'keyTimes="0;0.1;0.2;1" dur="5s" repeatCount="indefinite"/>'
           f'<path d="M26 -84C24 -114 30 -142 40 -142C50 -140 44 -110 38 -84Z" fill="{fur}"/>'
           f'<path d="M30 -88C29 -112 33 -134 39 -135C44 -133 39 -110 35 -88Z" fill="{ear_in}"/>'
           f'<path d="M27 -86C26 -110 30 -136 38 -140" stroke="{light}" stroke-width="1.4" fill="none" opacity="0.7"/></g>')
    nose = ('<g><animateTransform attributeName="transform" type="translate" values="0 0;0.6 -0.6;0 0;0.6 -0.6;0 0;0 0" '
            'keyTimes="0;0.04;0.08;0.12;0.16;1" dur="4s" repeatCount="indefinite"/>'
            '<path d="M57 -64q2 -2 3 0q0 2 -1.5 3q-1.5 -1 -1.5 -3z" fill="#e28c96"/><circle cx="58" cy="-63.6" r="0.5" fill="#fff" opacity="0.7"/></g>')
    place = f'transform="translate({x} {y}) scale({s})"'
    return f'<g {place}>{body}</g>' + motion(f'<g {place}>{ear}{nose}</g>')


def egg(cx, cy, rx, ry, base, deco, kind, rot=0) -> str:
    cid = f"egg{int(cx)}x{int(cy)}"
    if kind == "zigzag":
        pts = " ".join(f"{f(cx - rx + i * rx / 3)},{f(cy + (-3 if i % 2 else 3))}" for i in range(7))
        d = (f'<polyline points="{pts}" fill="none" stroke="{deco}" stroke-width="2.4"/>'
             f'<path d="M{f(cx - rx)} {f(cy - ry * .45)}h{f(2 * rx)}M{f(cx - rx)} {f(cy + ry * .45)}h{f(2 * rx)}" stroke="{deco}" stroke-width="1.6"/>')
    elif kind == "dots":
        d = "".join(f'<circle cx="{f(cx + dx * rx)}" cy="{f(cy + dy * ry)}" r="{f(rx * .16)}" fill="{deco}"/>'
                    for dx, dy in [(-.4, -.35), (.35, -.25), (0, .05), (-.45, .35), (.4, .4), (0, -.65)])
    else:
        d = (f'<path d="M{f(cx - rx)} {f(cy - ry * .15)}h{f(2 * rx)}" stroke="{deco}" stroke-width="{f(ry * .22)}"/>'
             f'<path d="M{f(cx - rx)} {f(cy + ry * .3)}h{f(2 * rx)}" stroke="#ffffff" stroke-width="1.6" opacity="0.8"/>')
    return (f'<g transform="rotate({rot} {f(cx)} {f(cy + ry)})"><clipPath id="{cid}"><ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{rx}" ry="{ry}"/></clipPath>'
            f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{rx}" ry="{ry}" fill="{base}"/><g clip-path="url(#{cid})">{d}'
            f'<ellipse cx="{f(cx + rx * .35)}" cy="{f(cy + ry * .2)}" rx="{f(rx * .9)}" ry="{ry}" fill="#000" opacity="0.08"/></g>'
            f'<ellipse cx="{f(cx - rx * .35)}" cy="{f(cy - ry * .45)}" rx="{f(rx * .22)}" ry="{f(ry * .18)}" fill="#fff" opacity="0.5"/></g>')


def easter_layer(dark: bool) -> str:
    eggs = (["#c9799c", "#6f9fcf", "#d8ad4c", "#9a7fc9", "#7dbb9a"] if dark
            else ["#f39bbf", "#7fb7ea", "#f6c652", "#b99be3", "#8fd3ad"])
    p = [bunny(604, 400, 1.0, dark, "d" if dark else "l")]
    # basket with eggs
    bx, by = 470, 412
    wick, wick2 = ("#8a6038", "#6e4b2c") if dark else ("#c08a4c", "#a8763f")
    p.append(f'<ellipse cx="{bx}" cy="{by + 26}" rx="48" ry="6" fill="#000" opacity="0.12"/>'
             f'<path d="M{bx - 40} {by - 10}q40 -70 80 0" stroke="{"#7a5634" if dark else "#a8763f"}" stroke-width="5" fill="none"/>'
             + egg(bx - 20, by - 14, 11, 14, eggs[0], "#ffffff", "zigzag", -12) + egg(bx + 2, by - 18, 11, 14, eggs[1], "#ffffff", "dots")
             + egg(bx + 22, by - 13, 11, 14, eggs[2], "#ffffff", "band", 12)
             + f'<path d="M{bx - 44} {by - 6}h88l-8 34h-72z" fill="{wick}"/>'
             + "".join(f'<path d="M{f(bx - 43 + row * 2 + col * 11)} {by - 1 + row * 6}q{2.75} {-2 if (row + col) % 2 else 2} 5.5 0" stroke="{wick2}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
                       for row in range(5) for col in range(8 - (row > 3)))
             + "".join(f'<path d="M{bx - 38 + i * 11} {by - 4}l{f(1 + i * .1)} 31" stroke="{wick2}" stroke-width="1" opacity="0.6"/>' for i in range(8))
             + f'<path d="M{bx - 46} {by - 8}h92v5h-92z" fill="{wick2}"/><path d="M{bx - 46} {by - 7}h92" stroke="#ffffff" stroke-width=".8" opacity="0.25"/>'
             + f'<path d="M{bx - 34} {by - 24}c-10 -8 -14 2 -4 4zM{bx - 34} {by - 24}c4 -12 12 -6 4 2z" fill="#e85d8a"/><path d="M{bx - 34} {by - 24}l-4 10M{bx - 34} {by - 24}l2 11" stroke="#e85d8a" stroke-width="2"/>')
    # eggs hidden in the grass, rocking
    for (x, y, c, k, rot, dl) in [(150, 446, 3, "dots", -10, 0), (240, 462, 4, "zigzag", 8, 1), (680, 440, 0, "band", -6, 2),
                                  (530, 458, 1, "zigzag", 10, .6), (60, 430, 2, "band", 4, 1.4), (-160, 452, 1, "dots", 6, .3)]:
        p.append(motion(f'<g><animateTransform attributeName="transform" type="rotate" values="0 {x} {y + 14};-7 {x} {y + 14};0 {x} {y + 14};7 {x} {y + 14};0 {x} {y + 14}" '
                        f'dur="3s" begin="-{dl}s" repeatCount="indefinite"/>{egg(x, y, 10, 13, eggs[c], "#ffffff", k, rot)}</g>'))
    # winged bells flying back from Rome, swinging and ringing, low enough to clear the dashboard header
    bell, bell_hi, bell_lo, ribbon = ("#d9b04a", "#f0d27a", "#9a7428", "#c9799c") if dark else ("#e8b83c", "#fde49a", "#b0821e", "#e85d8a")
    uid = "d" if dark else "l"
    for i, (x, y, s, dl, rot) in enumerate([(455, 150, 1.25, 0, -12), (548, 196, .95, 1.5, 10)]):
        g = f"bell{uid}{i}"
        wing = ('<path d="M0 0C6 -10 18 -16 30 -14C24 -10 28 -8 22 -4C26 -2 22 2 16 1C18 4 12 6 6 4Z" fill="#ffffff" stroke="#c4cada" stroke-width="0.7"/>'
                '<path d="M4 -1C12 -8 20 -11 26 -12M6 2C12 -2 18 -4 22 -4" stroke="#d8dce8" stroke-width="0.8" fill="none"/>')
        flap = '<animateTransform attributeName="transform" type="scale" values="1 1;1 0.45;1 1" dur="0.5s" repeatCount="indefinite"/>'
        p.append(motion(
            f'<g transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" values="{x} {y};{x} {y - 8};{x} {y}" dur="3.5s" begin="-{dl}s" repeatCount="indefinite"/>'
            f'<g transform="scale({s})"><linearGradient id="{g}" x1="0" x2="1"><stop offset="0" stop-color="{bell_lo}"/><stop offset="0.3" stop-color="{bell_hi}"/>'
            f'<stop offset="0.55" stop-color="{bell}"/><stop offset="1" stop-color="{bell_lo}"/></linearGradient>'
            f'<g transform="translate(-13 -6)"><g transform="scale(-1 1)">{flap}{wing}</g></g><g transform="translate(13 -6)"><g>{flap}{wing}</g></g>'
            f'<g transform="rotate({rot})"><animateTransform attributeName="transform" type="rotate" values="{rot};{-rot};{rot}" dur="1.8s" begin="-{dl}s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" values="-16 0 12;16 0 12;-16 0 12" dur="1.8s" begin="-{f(dl + .25)}s" repeatCount="indefinite"/>'
            f'<path d="M0 12v12" stroke="{bell_lo}" stroke-width="1.6"/><circle cx="0" cy="25" r="3.4" fill="{bell_lo}"/></g>'
            f'<path d="M-4 -20a4 4 0 1 1 8 0" stroke="{bell_lo}" stroke-width="2.4" fill="none"/>'
            f'<path d="M-15 15C-15 0 -14 -18 0 -20C14 -18 15 0 15 15Q19 19 22 21H-22Q-19 19 -15 15Z" fill="url(#{g})"/>'
            f'<ellipse cx="0" cy="21" rx="22" ry="3" fill="{bell_lo}"/><ellipse cx="0" cy="21.4" rx="18" ry="1.8" fill="#3a2a10" opacity="0.55"/>'
            f'<path d="M-14.6 4Q0 7 14.6 4M-15 8Q0 11 15 8" stroke="{bell_lo}" stroke-width="1.1" fill="none"/>'
            f'<path d="M-9 -12C-11 -4 -11 6 -12 14" stroke="#fff" stroke-width="2.4" fill="none" opacity="0.45" stroke-linecap="round"/>'
            f'<circle cx="-6" cy="6.3" r="0.8" fill="{bell_lo}"/><circle cx="0" cy="7" r="0.8" fill="{bell_lo}"/><circle cx="6" cy="6.3" r="0.8" fill="{bell_lo}"/>'
            f'<path d="M0 -21c-9 -11 -20 -6 -15 1c4 5 11 0 15 -1c4 1 11 6 15 1c5 -7 -6 -12 -15 -1z" fill="{ribbon}"/>'
            f'<path d="M0 -21c-6 -6 -12 -5 -11 -1M0 -21c6 -6 12 -5 11 -1" stroke="#fff" stroke-width="0.8" fill="none" opacity="0.5"/>'
            f'<circle cx="0" cy="-21" r="2.6" fill="{_blend(ribbon, "#000000", .15)}"/>'
            f'<path d="M-1.5 -19.5q-4 10 -10 18l3 -1l-1 3M1.5 -19.5q4 10 11 17l-3 0l2 2.6" stroke="{ribbon}" stroke-width="2.4" fill="none" stroke-linejoin="round"/>'
            '</g></g></g>'))
    return "".join(p)


# ----------------------------------------------------------------------------- summer
def frond(x0: float, y0: float, ang: float, ln: float, droop: float) -> tuple[str, str, str]:
    """A coconut palm frond: an arching rib with lance-shaped leaflets hanging from both sides under
    their own weight, longest mid-frond. Returns (rib, upper leaflets, lower leaflets)."""
    ex, ey = x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln + droop
    cx, cy = x0 + math.cos(ang) * ln * .5, y0 + math.sin(ang) * ln * .5 - ln * .28
    rib = f"M{_n(x0)} {_n(y0)}Q{_n(cx)} {_n(cy)} {_n(ex)} {_n(ey)}"
    up, low = [], []
    for i in range(2, 21):
        t = i / 21
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * ex
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * ey
        tx, ty = 2 * (1 - t) * (cx - x0) + 2 * t * (ex - cx), 2 * (1 - t) * (cy - y0) + 2 * t * (ey - cy)
        n = math.hypot(tx, ty) or 1
        tx, ty = tx / n, ty / n
        L = ln * .36 * (.35 + .9 * math.sin(math.pi * min(1, t * 1.15)))
        for side, bucket in ((1, up), (-1, low)):
            nx, ny = ty * side, -tx * side                      # the side's normal
            dx, dy = tx * .35 + nx * .45, ty * .35 + ny * .45 + .75   # swept forward and hanging down
            m = math.hypot(dx, dy)
            dx, dy = dx / m, dy / m
            w = L * .09
            qx, qy = -dy * w, dx * w
            mx, my = px + dx * L * .45, py + dy * L * .45
            bucket.append(f"M{f(px)} {f(py)}Q{f(mx + qx)} {f(my + qy)} {f(px + dx * L)} {f(py + dy * L)}Q{f(mx - qx)} {f(my - qy)} {f(px)} {f(py)}Z")
    return rib, "".join(up), "".join(low)


def gull() -> str:
    """A gliding herring gull seen from below-side: white body, grey wings with black tips, a slow
    flap of the bent wings."""
    up = "M-2 -1C-6 -8 -11 -10 -18 -7L-14 -3C-10 -3 -6 0 -2 2ZM2 -1C6 -8 11 -10 18 -7L14 -3C10 -3 6 0 2 2Z"
    down = "M-2 -1C-6 -3 -11 -1 -17 3L-13 4C-9 3 -5 3 -2 2ZM2 -1C6 -3 11 -1 17 3L13 4C9 3 5 3 2 2Z"
    tip_up = "M-18 -7L-14 -3L-15.6 -7.6ZM18 -7L14 -3L15.6 -7.6Z"
    tip_down = "M-17 3L-13 4L-14.4 2ZM17 3L13 4L14.4 2Z"
    return ('<g transform="scale(1.3)">' +f'<path d="{up}" fill="#c4ccd6" stroke="#8a96a4" stroke-width=".4"><animate attributeName="d" values="{up};{down};{up}" dur="1.6s" repeatCount="indefinite"/></path>'
            f'<path d="{tip_up}" fill="#2a2a30"><animate attributeName="d" values="{tip_up};{tip_down};{tip_up}" dur="1.6s" repeatCount="indefinite"/></path>'
            '<ellipse cx="0" cy="1" rx="4.2" ry="1.8" fill="#ffffff"/><circle cx="-4" cy=".4" r="1.4" fill="#ffffff"/>'
            '<path d="M-5.2 .4l-1.8 .4l1.8 .3z" fill="#f2b43a"/><path d="M4 1l2.4 -.6l-.4 1.4z" fill="#ffffff"/></g>')


def towel(dark: bool) -> str:
    """A striped beach towel lying flat on the sand in perspective, fringed at both ends, a soft
    ripple across it, with a pair of flip-flops."""
    base, stripe = ("#3aa0d8", "#ffffff") if not dark else ("#2b6f99", "#c8d0d8")
    # corners: near edge wider than the far one (perspective)
    a, b, c, d = (104, 470), (184, 462), (172, 446), (112, 452)
    def lerp(p: tuple[float, float], q: tuple[float, float], t: float) -> tuple[float, float]:
        return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
    out = [f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}L{c[0]} {c[1]}L{d[0]} {d[1]}Z" fill="{base}"/>']
    for t0, t1 in [(.12, .2), (.32, .4), (.6, .68), (.8, .88)]:  # stripes across the towel's length
        p0, p1, p2, p3 = lerp(a, b, t0), lerp(a, b, t1), lerp(d, c, t1), lerp(d, c, t0)
        out.append(f'<path d="M{f(p0[0])} {f(p0[1])}L{f(p1[0])} {f(p1[1])}L{f(p2[0])} {f(p2[1])}L{f(p3[0])} {f(p3[1])}Z" fill="{stripe}" opacity="0.9"/>')
    m0, m1 = lerp(a, b, .5), lerp(d, c, .5)
    out.append(f'<path d="M{f(m0[0] - 3)} {f(m0[1])}Q{f(m0[0] + 2)} {f((m0[1] + m1[1]) / 2)} {f(m1[0] - 2)} {f(m1[1])}" stroke="#000" stroke-width="3" opacity="0.07" fill="none"/>')
    fringe = "".join(f"M{f(lerp(a, d, t)[0])} {f(lerp(a, d, t)[1])}l-2.4 .6M{f(lerp(b, c, t)[0])} {f(lerp(b, c, t)[1])}l2.4 -.6" for t in [i / 7 for i in range(8)])
    out.append(f'<path d="{fringe}" stroke="{stripe}" stroke-width=".8" stroke-linecap="round"/>')
    out.append('<path d="M126 476q-2 -6 1 -9q3 2 2 9q-1 2 -3 0zM133 477q-2 -6 1 -9q3 2 2 9q-1 2 -3 0z" fill="#f2a516"/>'
               '<path d="M127 470l1 2l1 -2M134 471l1 2l1 -2" stroke="#e8505b" stroke-width=".8" fill="none"/>')
    return "".join(out)


BOATS = [(452, 552, 250, 386), (326, 362, 290, 324), (-145, -115, 294, 320)]  # x0, x1, y0, y1 of the sailboats and their reflections


def summer(dark: bool) -> str:
    k = "d" if dark else "l"
    defs, p = [], []
    if dark:
        sea, sand = ("#1f4a70", "#0f2a45"), ("#6e5d45", "#54452f")
        p.append(stars(70, 61, "#ffffff", 280, twinkles=lambda x, y: y < 230))
        p.append(moon(600, 86, 26, "#f7eccb", "#f7eccb"))
        head, head2 = "#203248", "#2a4058"
    else:
        sea, sand = ("#4fb6df", "#2a7fb8"), ("#f6dfaf", "#e8c588")
        defs.append(rad("sun" + k, [(0, "#fff6c9", 1), (.35, "#ffd65c", .9), (1, "#ffb43c", 0)]))
        p.append(f'<circle cx="600" cy="92" r="110" fill="url(#sun{k})"/>')
        p.append("".join(f'<path d="M600 42l4 -16h-8z" transform="rotate({a} 600 92)" fill="#ffc94a" opacity="0.7"/>' for a in range(0, 360, 30)))
        p.append('<circle cx="600" cy="92" r="34" fill="#fff3b8"/>')
        p.append(cloud(-200, 70, .7, "#ffffff", .85, 30, 75) + cloud(150, 60, .8, "#ffffff", .9, 30, 70) + cloud(380, 36, .6, "#ffffff", .85, -20, 80))
        head, head2 = "#7fa596", "#9cbfae"
    defs.append(lin("sea" + k, [(0, big(sea[0])), (1, big(sea[1]))]))
    defs.append(lin("sand" + k, [(0, big(sand[0])), (1, sand[1])]))
    # headland with lighthouse
    p.append(f'<path d="M420 302C470 270 520 262 560 266C620 272 660 250 720 246V304H420Z" fill="{head}"/>')
    p.append(f'<path d="M440 302C490 284 540 280 590 288C640 294 680 280 720 280V304H440Z" fill="{head2}" opacity="0.7"/>')
    lx, ly = 688, 252
    white_c, red_c = ("#d9d2c7", "#a8343a") if dark else ("#ffffff", "#d64545")
    shade_t = "#000"
    p.append(f'<path d="M{lx - 26} {ly + 2}q8 -10 20 -8q6 -6 16 -2q10 -2 16 10z" fill="{_blend(head, "#000000", .25)}"/>'  # rocks
             f'<path d="M{lx - 30} {ly}h14v-10l7 -6l7 6v10" fill="{white_c}"/><path d="M{lx - 31} {ly - 10}l8 -7l8 7z" fill="{red_c}"/>'  # keeper's house
             f'<rect x="{lx - 26}" y="{ly - 8}" width="3" height="4" fill="#5a7890"/>'
             f'<path d="M{lx - 8} {ly}L{lx - 5} {ly - 62}H{lx + 5}L{lx + 8} {ly}Z" fill="{white_c}"/>'
             + "".join(f'<path d="M{f(lx - 8 + 3 * k0)} {f(ly - 62 * k0)}L{f(lx - 8 + 3 * k1)} {f(ly - 62 * k1)}H{f(lx + 8 - 3 * k1)}L{f(lx + 8 - 3 * k0)} {f(ly - 62 * k0)}Z" fill="{red_c}"/>'
                       for k0, k1 in [(.12, .26), (.42, .56), (.72, .86)])
             + f'<path d="M{lx + 1} {ly}L{lx + 2} {ly - 62}H{lx + 5}L{lx + 8} {ly}Z" fill="{shade_t}" opacity="0.14"/>'
             f'<rect x="{lx - 1.5}" y="{ly - 40}" width="3" height="5" rx="1.5" fill="#5a7890"/>'
             f'<path d="M{lx - 9} {ly - 62}h18v2h-18zM{lx - 9} {ly - 67}h18M{lx - 9} {ly - 67}v5M{lx - 5} {ly - 67}v5M{lx} {ly - 67}v5M{lx + 5} {ly - 67}v5M{lx + 9} {ly - 67}v5" '
             f'stroke="#2a2a2a" stroke-width="1" fill="#2a2a2a"/>'
             f'<rect x="{lx - 5}" y="{ly - 76}" width="10" height="10" fill="{"#ffe28a" if dark else "#bfe0ef"}"/>'
             f'<path d="M{lx - 5} {ly - 76}v10M{lx} {ly - 76}v10M{lx + 5} {ly - 76}v10" stroke="#2a2a2a" stroke-width="1"/>'
             f'<path d="M{lx - 7} {ly - 76}q7 -9 14 0z" fill="{red_c}"/><path d="M{lx} {ly - 81}v-5" stroke="#2a2a2a" stroke-width="1.2"/><circle cx="{lx}" cy="{ly - 86}" r="1.2" fill="#2a2a2a"/>')
    if dark:
        p.append(motion(f'<g><animateTransform attributeName="transform" type="rotate" values="20 {lx} {ly - 71};-30 {lx} {ly - 71};20 {lx} {ly - 71}" dur="6s" repeatCount="indefinite"/>'
                        f'<linearGradient id="beam"><stop offset="0" stop-color="#ffe28a" stop-opacity="0.35"/><stop offset="1" stop-color="#ffe28a" stop-opacity="0"/></linearGradient>'
                        f'<path d="M{lx} {ly - 71}L{lx - 260} {ly - 101}L{lx - 260} {ly - 47}Z" fill="url(#beam)" transform="scale(-1 1) translate({-2 * lx} 0)"/></g>'))
    # sea, glittering
    p.append(f'<rect x="{X0}" y="300" width="{W - X0}" height="110" fill="url(#sea{k})"/>')
    r = random.Random(71)
    spots = [(r.uniform(X0, W), r.uniform(306, 384), r.uniform(6, 18)) for _ in range(56)]
    glints = "".join(f'<path d="M{f(x)} {f(y)}h{f(w)}" stroke-width="1.2" opacity="0.5">{twinkle(r.uniform(2, 4), r.uniform(0, 4), .05)}</path>'
                     for x, y, w in spots if not any(bx0 < x + w and x < bx1 and by0 < y < by1 for bx0, bx1, by0, by1 in BOATS))  # glints sit on open water
    p.append(motion(f'<g stroke="#ffffff" stroke-linecap="round">{glints}</g>'))
    rc = "#fff3b8" if not dark else "#f7eccb"
    p.append(motion("".join(f'<ellipse cx="600" cy="{306 + i * 9}" rx="{f(22 - i * 1.4 + (i % 2) * 6)}" ry="1.6" fill="{rc}" opacity="{f(.7 - i * .05)}">'
                            f'{twinkle(1.8, i * .3, .3)}</ellipse>' for i in range(10))))
    # swell: long low crests, closer and more marked towards the beach
    r = random.Random(74)
    swell = []
    for row in range(7):
        y0 = 312 + row * row * 1.7
        x = X0 + r.uniform(0, 40)
        while x < W:
            w = r.uniform(30, 70) * (1 + row * .25)
            if not any(bx0 < x + w and x < bx1 and by0 < y0 < by1 for bx0, bx1, by0, by1 in BOATS):  # never across a boat
                swell.append(f"M{_n(x)} {_n(y0 + r.uniform(-2, 2))}q{_n(w / 2)} {f(-1.2 - row * .3)} {_n(w)} 0")
            x += w + r.uniform(20, 60)
    p.append(f'<path d="{"".join(swell)}" stroke="#ffffff" stroke-width="1.1" fill="none" opacity="0.35" stroke-linecap="round"/>')
    # foam where the waves break near the shore: soft broken lines, no solid band
    foam = []
    for row, y0 in enumerate((386, 392)):
        x = X0 + row * 23
        while x < W:
            w = r.uniform(26, 54)
            foam.append(f"M{_n(x)} {y0 + r.uniform(-1.5, 1.5):.0f}q{_n(w * .3)} -3 {_n(w * .6)} -1q{_n(w * .2)} 1 {_n(w * .4)} 1")
            x += w + r.uniform(8, 26)
    p.append(f'<path d="{"".join(foam)}" stroke="#ffffff" stroke-width="1.6" fill="none" opacity="0.7" stroke-linecap="round"/>')
    # sailboats (still: they sit between the waves)
    hull, sail, sail2 = ("#d9e2ea", "#e7e1d3", "#c96a45") if dark else ("#ffffff", "#ffffff", "#ef7b45")
    sail_sh = _blend(sail, "#7a8a9a", .25)
    p.append('<g transform="rotate(-1.5 500 352)">'
             f'<path d="M458 343Q462 357 476 360H530Q542 356 548 343Z" fill="{hull}"/>'                  # hull, curved below
             f'<path d="M459 346Q464 356 476 358H530Q541 355 547 346" stroke="#1f5f8a" stroke-width="2.4" fill="none"/>'  # waterline stripe
             '<path d="M458 343H548" stroke="#8a6a4a" stroke-width="1.6"/><path d="M480 343v-4h22v4z" fill="#e8e2d8"/>'  # deck, cabin
             '<path d="M484 340h3v2h-3zM491 340h3v2h-3z" fill="#5a7890"/>'
             '<path d="M500 343V258" stroke="#6b5a48" stroke-width="2"/><path d="M500 330H538" stroke="#6b5a48" stroke-width="1.6"/>'  # mast, boom
             f'<path d="M502 262Q526 298 537 328H502Z" fill="{sail}"/><path d="M502 262Q526 298 537 328" stroke="{sail_sh}" stroke-width="1" fill="none"/>'
             f'<path d="M503 290L526 290M503 310L532 310" stroke="{sail_sh}" stroke-width=".6"/>'
             f'<path d="M498 266Q478 304 462 340H498Z" fill="{sail2}"/><path d="M498 266L462 340" stroke="#000" stroke-opacity=".12" stroke-width="1"/>'
             '<path d="M500 258l12 4l-12 4z" fill="#d64545"/><path d="M500 260L460 343" stroke="#6b5a48" stroke-width=".6"/></g>'
             f'<path d="M462 362h84" stroke="#ffffff" stroke-width="1.4" opacity="0.5" stroke-dasharray="6 4"/>'
             f'<path d="M478 366h48M484 371h36M490 376h24M466 372h8M496 382h12" stroke="{hull}" stroke-width="1.6" opacity="0.3" stroke-linecap="round"/>'  # reflection
             )
    for (bx, by, bs, op, jib) in [(342, 318, .26, .85, sail2), (-131, 314, .2, .75, sail)]:  # distant sailboats, same rig in small
        p.append(f'<g transform="translate({bx} {by}) scale({bs})" opacity="{op}">'
                 f'<path d="M-42 0Q-38 14 -24 17H30Q42 13 48 0Z" fill="{hull}"/><path d="M-41 3Q-36 13 -24 15H30Q41 12 47 3" stroke="#1f5f8a" stroke-width="3" fill="none"/>'
                 f'<path d="M0 0V-86" stroke="#6b5a48" stroke-width="3"/><path d="M2 -82Q26 -46 37 -14H2Z" fill="{sail}"/>'
                 f'<path d="M-2 -78Q-22 -40 -38 -4H-2Z" fill="{jib}"/><path d="M2 -82Q26 -46 37 -14" stroke="{sail_sh}" stroke-width="2" fill="none"/></g>'
                 f'<path d="M{bx - 10} {by + 6}h20" stroke="#ffffff" stroke-width="1" opacity="0.5"/>')
    # beach, wet sand at the water's edge and a lace of foam washing in and out
    shore = f"M{X0} 402C-240 396 -120 410 0 404C150 392 300 410 450 400C560 393 640 404 720 398"
    p.append(f'<path d="{shore}V480H{X0}Z" fill="url(#sand{k})"/>')
    p.append(f'<path d="{shore}" stroke="{_blend(sand[0], "#6a4a2a", .25)}" stroke-width="7" fill="none" opacity="0.35"/>')
    p.append(motion(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 3;0 0" dur="5s" repeatCount="indefinite"/>'
                    f'<path d="{shore}" stroke="#ffffff" stroke-width="2.4" fill="none" opacity="0.8" stroke-dasharray="14 3 6 3" stroke-linecap="round"/>'
                    f'<path d="{shore}" stroke="#ffffff" stroke-width="1" fill="none" opacity="0.5" transform="translate(0 3)" stroke-dasharray="3 5"/></g>'))
    r = random.Random(73)
    p.append('<g fill="#000" opacity="0.10">' + "".join(f'<circle cx="{_n(r.uniform(X0, W))}" cy="{_n(r.uniform(414, 476))}" r="{f(r.uniform(.6, 1.4))}"/>' for _ in range(110)) + "</g>")
    # parasol, towel, ball
    stripes = ["#e8505b", "#ffffff"] if not dark else ["#a8434b", "#d8d2c8"]
    p.append('<ellipse cx="150" cy="458" rx="64" ry="7" fill="#000" opacity="0.12"/>'
             + towel(dark) +
             '<path d="M166 462L150 360" stroke="#7a5a3a" stroke-width="3"/>')
    xs = [86 + i * 128 / 6 for i in range(7)]
    can = "".join(f'<path d="M150 356L{f(xs[i])} 394Q{f((xs[i] + xs[i + 1]) / 2)} 402 {f(xs[i + 1])} 394Z" fill="{stripes[i % 2]}"/>' for i in range(6))
    p.append(f'<g transform="rotate(-10 150 394)">{can}'

             '<circle cx="150" cy="355" r="3" fill="#7a5a3a"/></g>')
    p.append('<circle cx="236" cy="452" r="11" fill="#ffffff"/><path d="M225 452a11 11 0 0 1 22 0z" fill="#f6b731"/>'
             '<path d="M236 441a11 11 0 0 1 0 22a5 11 0 0 1 0 -22z" fill="#3aa0d8"/>')
    # palm tree: a leaning ringed trunk, feathered fronds, a cluster of coconuts
    trunk, ring = ("#9a7650", "#6b5134") if not dark else ("#5b4632", "#463624")
    p.append(f'<path d="M640 474C636 420 640 362 662 316L670 319C652 362 650 420 658 474Z" fill="{trunk}"/>'
             f'<path d="M648 474C645 420 649 364 666 318L670 319C652 362 650 420 658 474Z" fill="#000" opacity="0.12"/>')
    def trunk_at(t: float) -> tuple[float, float, float, float, float]:
        """Point, unit normal and width along the trunk's centre line (the mean of its two edges)."""
        P = [(649, 474), (643, 420), (646, 362), (666, 317.5)]
        u = 1 - t
        x = u ** 3 * P[0][0] + 3 * u * u * t * P[1][0] + 3 * u * t * t * P[2][0] + t ** 3 * P[3][0]
        y = u ** 3 * P[0][1] + 3 * u * u * t * P[1][1] + 3 * u * t * t * P[2][1] + t ** 3 * P[3][1]
        dx = 3 * u * u * (P[1][0] - P[0][0]) + 6 * u * t * (P[2][0] - P[1][0]) + 3 * t * t * (P[3][0] - P[2][0])
        dy = 3 * u * u * (P[1][1] - P[0][1]) + 6 * u * t * (P[2][1] - P[1][1]) + 3 * t * t * (P[3][1] - P[2][1])
        n = math.hypot(dx, dy) or 1
        return x, y, -dy / n, dx / n, 18 * u + 8 * t

    rings = ""
    for i in range(1, 18):  # a chevron across the trunk every few units, following its curve
        x, y, nx, ny, w = trunk_at(i / 18)
        hw = w / 2 - .6
        rings += (f"M{f(x - nx * hw)} {f(y - ny * hw)}Q{f(x)} {f(y + 2.4)} {f(x + nx * hw)} {f(y + ny * hw)}")
    p.append(f'<path d="{rings}" stroke="{ring}" stroke-width="1.4" fill="none" stroke-linecap="round"/>')
    leaf, leaf2, leaf3 = ("#4aa85a", "#2f7d41", "#1f5e30") if not dark else ("#2f6a40", "#214a2d", "#163a22")
    ribs, ups, lows = [], [], []
    for ang, ln, droop in [(-2.95, 82, 40), (-2.45, 72, 22), (-1.9, 58, 8), (-1.2, 58, 8), (-.65, 74, 24), (-.15, 84, 42), (2.6, 64, 34), (.5, 64, 34)]:
        rb, up, low = frond(666, 318, ang, ln, droop)
        ribs.append(rb)
        ups.append(up)
        lows.append(low)
    p.append(f'<path d="{"".join(lows)}" fill="{leaf3}"/><path d="{"".join(ups)}" fill="{leaf}"/>'
             f'<path d="{"".join(ribs)}" stroke="{leaf2}" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
             '<circle cx="661" cy="324" r="4.6" fill="#6b4a2a"/><circle cx="669" cy="325" r="4.6" fill="#5a3d22"/><circle cx="665" cy="330" r="4.6" fill="#6b4a2a"/>'
             '<circle cx="659.6" cy="322.6" r="1.4" fill="#fff" opacity="0.25"/><circle cx="667.6" cy="323.6" r="1.4" fill="#fff" opacity="0.2"/>')
    if not dark:
        for (x, y, dur) in [(420, 130, 26), (480, 160, 32)]:
            p.append(motion(f'<g transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" values="{x} {y};{x - 120} {y + 10};{x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
                            + gull() + '</g>'))
    return svg("".join(p), "".join(defs))


# ----------------------------------------------------------------------------- autumn
def autumn(dark: bool) -> str:
    leaves = ["#d9622b", "#e9a23b", "#b8432a", "#f0c050", "#9c3a1e"] if not dark else ["#a8502a", "#b88a3a", "#86361f", "#c9a24a", "#6e2c18"]
    p = []
    if dark:
        p.append(stars(44, 81, "#ffe9c9", 220))
        p.append(moon(560, 80, 30, "#f4c27a", "#f4b46a"))
        far, far2, field, field2, bird = "#3a2a3a", "#4a3036", "#4a3524", "#5a4029", "#c9b6a6"
    else:
        p.append(cloud(-180, 54, .8, "#fff7ec", .8, 30, 75) + cloud(140, 60, .9, "#fff7ec", .85, 30, 70) + cloud(420, 44, .7, "#fff7ec", .75, -24, 80))
        far, far2, field, field2, bird = "#d9b892", "#c99669", "#c79a55", "#d6ad66", "#6a5040"
    p.append(f'<path d="{ridge(296, 20, 5, 82)}" fill="{big(far)}"/>')
    line = (332, 14, 6, 84)
    p.append(f'<path d="{ridge(*line)}" fill="{big(far2)}"/>')
    sky = "#f4e2c8" if not dark else "#2a1d30"
    fall = ["#b5521f", "#c96a24", "#d98a2c", "#a03c1c", "#7c7a34"] if not dark else ["#6e3418", "#7c4420", "#8a5a28", "#5e2a16", "#4a4a26"]
    gold = ["#e8b13a", "#f0c450"] if not dark else ["#9a7a32", "#a88a3a"]
    pal = {"green": fall[:4], "lit": _blend(gold[1], "#ffffff", .2), "shade": _blend(fall[3], "#000000", .2), "trunk": "#4a3020" if not dark else "#2a1e18",
           "bloom": [(gold[0], gold[1]), (fall[2], _blend(fall[2], "#ffffff", .25))]}
    p.append(grove(lambda x: ridge_y(*line, x), X0 - 10, 730, dark, sky, 85, pal))
    p.append(f'<path d="{ridge(380, 10, 5, 86)}" fill="{big(field)}"/>')
    p.append(f'<path d="{ridge(398, 8, 6, 87)}" fill="{field2}" opacity="0.7"/>')
    trunk = "#5e3b24" if not dark else "#3e2718"
    tones = ([("#8a2e16", "#c8501f", "#ec8a30"), ("#a8501c", "#e08a2a", "#f6c050"), ("#7a2a14", "#b8401c", "#e2702a")] if not dark
             else [("#401a10", "#6e2c18", "#a8502a"), ("#5a2a14", "#8a4a22", "#b88a3a")])
    p.append(crown_tree(606, 406, 280, trunk, tones, "#f7cf62" if not dark else "#cfa24a", 88))
    # leaves on the ground
    r = random.Random(89)
    gl = {c: [] for c in leaves}
    for _ in range(150):
        x, y = r.uniform(X0, W), r.uniform(404, 478)
        ln, ang = r.uniform(5, 9), math.radians(r.uniform(-60, 60))
        dx, dy = math.cos(ang) * ln, math.sin(ang) * ln
        nx, ny = -dy * .32, dx * .32  # a fallen leaf: a pointed lens, its two halves bulging either side of the vein
        gl[r.choice(leaves)].append(f"M{f(x)} {f(y)}q{f(dx / 2 + nx)} {f(dy / 2 + ny)} {f(dx)} {f(dy)}q{f(-dx / 2 - nx)} {f(-dy / 2 - ny)} {f(-dx)} {f(-dy)}z")
    p.append("".join(f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in gl.items() if d))
    p.append(f'<path d="M520 410q80 -18 170 2q-80 14 -170 -2z" fill="{leaves[1]}" opacity="0.8"/>')
    # pumpkins, one lit at night
    pk, pk2 = ("#e8792b", "#c95f1c") if not dark else ("#c96a2a", "#a2521c")
    for (x, y, s) in [(520, 420, 1), (552, 428, .75), (110, 448, .9)]:
        face = ""
        if dark and s == 1:
            face = (f'<path d="M{x - 9} {y - 4}l4 -5l4 5zM{x + 1} {y - 4}l4 -5l4 5zM{x - 10} {y + 5}q10 7 20 0l-4 -2l-3 3l-3 -3l-3 3l-3 -3z" fill="#ffd76a"/>'
                    f'<circle cx="{x}" cy="{y}" r="34" fill="#ffb84a" opacity="0.12"/>')
        p.append(f'<g transform="translate({x} {y}) scale({s}) translate({-x} {-y})">'
                 f'<ellipse cx="{x}" cy="{y + 14}" rx="22" ry="3" fill="#000" opacity="0.15"/>'
                 f'<ellipse cx="{x - 9}" cy="{y}" rx="10" ry="14" fill="{pk2}"/><ellipse cx="{x + 9}" cy="{y}" rx="10" ry="14" fill="{pk2}"/>'
                 f'<ellipse cx="{x}" cy="{y}" rx="11" ry="15" fill="{pk}"/>'
                 f'<path d="M{x - 13} {y - 9}q-5 9 0 18M{x - 4} {y - 14}q-3 14 0 28M{x + 4} {y - 14}q3 14 0 28M{x + 13} {y - 9}q5 9 0 18" stroke="{pk2}" stroke-width="1.2" fill="none" opacity="0.8"/>'
                 f'<path d="M{x + 2} {y - 4}q8 0 12 8q-2 6 -6 8q4 -8 -6 -16z" fill="#000" opacity="0.12"/>'
                 f'<path d="M{x - 1} {y - 13}l1 -6q2 -3 5 -3l-1 2q-2 0 -2 2l-.4 5z" fill="#5a6a2a"/>'
                 f'<path d="M{x + 3} {y - 18}q6 -4 9 1q-5 2 -9 -1z" fill="#6a8a2a"/><path d="M{x + 4} {y - 18}q4 -6 8 -4" stroke="#6a8a2a" stroke-width=".8" fill="none"/>'
                 f'<ellipse cx="{x - 4}" cy="{y - 6}" rx="2.4" ry="5" fill="#fff" opacity="0.2"/>{face}</g>')
    wood = "#8a5a33" if not dark else "#5a3a22"
    grain, nail = _blend(wood, "#000000", .3), _blend(wood, "#ffffff", .3)
    p.append(f'<g fill="{wood}">' + "".join(f'<path d="M{20 + i * 34} 470v-46l5 -6l5 6v46z" transform="rotate({(-2, 1, 0, 3, -1, 2, -3)[i]} {25 + i * 34} 470)"/>' for i in range(7))
             + '<path d="M14 432l230 2v5l-230 -2zM14 452l230 -1v5l-230 1z"/></g>'
             + f'<path d="{"".join(f"M{22 + i * 34} 466v-36M{27 + i * 34} 462v-28" for i in range(7))}M20 434.6h60M110 435.4h80M30 454h70M140 453h60" stroke="{grain}" stroke-width=".6" opacity="0.7"/>'
             + f'<g fill="{nail}">' + "".join(f'<circle cx="{25 + i * 34}" cy="{y}" r=".8"/>' for i in range(7) for y in (434.5, 454)) + '</g>')
    # falling leaves
    r = random.Random(91)

    def leaf(c):
        return f'<path d="M0 -7C5 -4 6 3 0 8C-6 3 -5 -4 0 -7Z" fill="{c}"/><path d="M0 -6V8" stroke="#000" stroke-opacity="0.2" stroke-width="0.8"/>'
    p.append("".join(falling(leaf(r.choice(leaves)), r.uniform(440, 740), r.uniform(-180, -40), r.uniform(10, 16), r.uniform(0, 16)) for _ in range(16)))
    # leaves blown along the ground by gusts
    r = random.Random(93)
    for _ in range(14):
        y, x0, dur = r.uniform(410, 470), r.uniform(X0, 200), r.uniform(7, 11)
        hops = [(x0 + k * 130, y - (12 if k % 2 else 0) - r.uniform(0, 6)) for k in range(6)]
        vals = ";".join(f"{f(a)} {f(b)}" for a, b in hops)
        p.append(motion(f'<g transform="translate({f(hops[2][0])} {f(hops[2][1])})"><animateTransform attributeName="transform" type="translate" values="{vals}" '
                        f'dur="{f(dur)}s" begin="-{f(r.uniform(0, dur))}s" repeatCount="indefinite"/>'
                        f'<g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="{f(r.uniform(1.2, 2.2))}s" repeatCount="indefinite"/>'
                        f'{leaf(r.choice(leaves))}</g></g>'))
    # migrating birds
    flock = "".join(f'<path d="M{dx - 6} {dy}q3 -4 6 0q3 -4 6 0" stroke="{bird}" stroke-width="1.6" fill="none" stroke-linecap="round">'
                    f'<animate attributeName="d" values="M{dx - 6} {dy}q3 -4 6 0q3 -4 6 0;M{dx - 6} {dy - 2}q3 2 6 2q3 0 6 -2;M{dx - 6} {dy}q3 -4 6 0q3 -4 6 0" '
                    f'dur="0.9s" begin="-{f(i * .2)}s" repeatCount="indefinite"/></path>'
                    for i, (dx, dy) in enumerate([(0, 0), (14, 8), (28, 16), (14, -8), (28, -16)]))
    p.append(motion(f'<g transform="translate(430 98)"><animateTransform attributeName="transform" type="translate" values="520 110;300 80" dur="40s" repeatCount="indefinite"/>{flock}</g>'))
    return svg("".join(p))


# ----------------------------------------------------------------------------- winter
def pine_tree(x, y, h, c, cap) -> str:
    """A snowy spruce: five tiers of drooping, jagged boughs, the right side in shade, a band of snow
    lying along the top of each tier."""
    w = h * .55
    dark_c = _blend(c, "#000000", .25)
    out = [f'<path d="M{f(x - h * .035)} {f(y)}v{f(-h * .14)}h{f(h * .07)}v{f(h * .14)}z" fill="#4a3426"/>']
    tiers = 5
    for i in range(tiers):
        t0 = i / tiers * .82
        top, bot = y - h + h * t0, y - h * .1 - h * (1 - (i + 1) / tiers) * .86
        ww = w * (.35 + .65 * (i + 1) / tiers)
        hw = ww / 2
        teeth = 4
        edge = "".join(f"L{f(x + hw - hw * 2 * (k + .5) / teeth)} {f(bot - h * .03)}L{f(x + hw - hw * 2 * (k + 1) / teeth)} {f(bot + h * .015)}" for k in range(teeth))
        out.append(f'<path d="M{f(x)} {f(top)}Q{f(x + hw * .5)} {f(top + (bot - top) * .6)} {f(x + hw)} {f(bot + h * .015)}{edge}Q{f(x - hw * .5)} {f(top + (bot - top) * .6)} {f(x)} {f(top)}Z" fill="{c}"/>')
        out.append(f'<path d="M{f(x)} {f(top)}Q{f(x + hw * .5)} {f(top + (bot - top) * .6)} {f(x + hw)} {f(bot + h * .015)}L{f(x + hw * .1)} {f(bot)}Z" fill="{dark_c}"/>')
        sn = top + (bot - top) * .5
        out.append(f'<path d="M{f(x)} {f(top)}Q{f(x + hw * .3)} {f(sn - (bot - top) * .1)} {f(x + hw * .62)} {f(sn + (bot - top) * .1)}'
                   f'q{f(-hw * .15)} {f(-(bot - top) * .02)} {f(-hw * .28)} {f((bot - top) * .06)}q{f(-hw * .2)} {f(-(bot - top) * .1)} {f(-hw * .38)} {f(-(bot - top) * .02)}'
                   f'q{f(-hw * .25)} {f((bot - top) * .08)} {f(-hw * .5)} {f(-(bot - top) * .02)}q{f(-hw * .1)} 0 {f(-hw * .2)} {f(-(bot - top) * .08)}'
                   f'Q{f(x - hw * .3)} {f(sn - (bot - top) * .1)} {f(x)} {f(top)}Z" fill="{cap}"/>')
    return "".join(out)


def massif(x0: float, x1: float, base: float, peaks: list[tuple[float, float]], seed: int, rock: str, snow: str,
           snowline: float, shade_op: float) -> str:
    """A mountain range: a jagged crest (peaks joined by a noisy ridge), its faces turned away from
    the light in shade, snowfields reaching down the gullies below the summits."""
    r = random.Random(seed)
    knots = [(x0, base)] + peaks + [(x1, base)]
    crest: list[tuple[float, float]] = []
    for (ax, ay), (bx, by) in zip(knots, knots[1:], strict=False):
        n = max(4, int(abs(bx - ax) / 6))
        for i in range(n):
            t = i / n
            j = r.uniform(-1, 1) * min(6, abs(bx - ax) * .04) * math.sin(math.pi * t)
            crest.append((ax + (bx - ax) * t, ay + (by - ay) * t + j))
    crest.append(knots[-1])
    out = [f'<path d="M{"L".join(f"{f(x)} {f(y)}" for x, y in crest)}V{base + 40}H{x0}Z" fill="{big(rock)}"/>']
    # snow: down from the crest, deeper the higher the ground, ragged along gullies
    lower = []
    for x, y in crest:
        depth = max(0.0, (snowline - y)) * .55 * (1 + .35 * math.sin(x * .21) + .25 * math.sin(x * .57))
        lower.append((x, y + depth))
    snow_d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in crest) + "L" + "L".join(f"{f(x)} {f(y)}" for x, y in reversed(lower)) + "Z"
    out.append(f'<path d="{snow_d}" fill="{snow}"/>')
    # shade: every stretch of crest going down to the right has its face below it in shadow
    shade = []
    for (ax, ay), (bx, by) in zip(knots[1:-1], knots[2:], strict=False):
        if by > ay:
            shade.append(f"M{f(ax)} {f(ay)}L{f(bx)} {f(by)}L{f(ax + (bx - ax) * .2)} {f(base + 40)}Z")
    if shade:
        out.append(f'<path d="{"".join(shade)}" fill="#1a2a44" opacity="{shade_op}"/>')
    # rock ribs showing through the snow
    ribs = "".join(f"M{f(px)} {f(py + 4)}l{f(r.uniform(-6, 6))} {f(r.uniform(10, 22))}" for px, py in peaks for _ in range(2))
    out.append(f'<path d="{ribs}" stroke="{rock}" stroke-width="2.2" stroke-linecap="round" opacity="0.7"/>')
    return "".join(out)


def _profile_head(cx, cy, r, skin, hair, PE):
    """A head in profile facing right, in the style of people.figure(): a shaded skull and jaw, a
    nose and chin, an ear, an eye with its iris and lid, lips, a rosy cheek."""
    sk = PE.skin_grad(skin)
    edge = _blend(skin, "#000000", .38)
    return (f'<path d="M{f(cx - r)} {f(cy)}C{f(cx - r)} {f(cy - r * 1.2)} {f(cx + r * .9)} {f(cy - r * 1.2)} {f(cx + r * .95)} {f(cy - r * .2)}'
            f'L{f(cx + r * 1.32)} {f(cy + r * .22)}L{f(cx + r * .98)} {f(cy + r * .4)}Q{f(cx + r * 1.05)} {f(cy + r * .7)} {f(cx + r * .85)} {f(cy + r * .85)}'
            f'Q{f(cx + r * .5)} {f(cy + r * 1.15)} {f(cx)} {f(cy + r * 1.05)}Q{f(cx - r)} {f(cy + r * .8)} {f(cx - r)} {f(cy)}Z" fill="url(#{sk})" stroke="{edge}" stroke-width=".3"/>'
            f'<path d="M{f(cx - r * .5)} {f(cy - r * .05)}q{f(r * .36)} {f(-r * .06)} {f(r * .3)} {f(r * .4)}q{f(-r * .16)} {f(r * .2)} {f(-r * .34)} {f(r * .04)}z" fill="{skin}" stroke="{edge}" stroke-width=".25"/>'
            f'<path d="M{f(cx + r * .32)} {f(cy - r * .18)}q{f(r * .22)} {f(-r * .16)} {f(r * .4)} 0q{f(-r * .2)} {f(r * .14)} {f(-r * .4)} 0z" fill="#fbf8f4"/>'
            f'<circle cx="{f(cx + r * .58)}" cy="{f(cy - r * .2)}" r="{f(r * .1)}" fill="#3a2a1a"/>'
            f'<path d="M{f(cx + r * .3)} {f(cy - r * .24)}q{f(r * .24)} {f(-r * .2)} {f(r * .46)} 0" stroke="#2a1a12" stroke-width=".35" fill="none"/>'
            f'<path d="M{f(cx + r * .7)} {f(cy + r * .62)}q{f(r * .14)} {f(r * .06)} {f(r * .24)} {f(-r * .04)}" stroke="#a83a3a" stroke-width=".45" fill="none"/>'
            f'<ellipse cx="{f(cx + r * .4)}" cy="{f(cy + r * .3)}" rx="{f(r * .26)}" ry="{f(r * .16)}" fill="#e85a4a" opacity=".35"/>'
            f'<path d="M{f(cx - r * .9)} {f(cy + r * .3)}q{f(-r * .1)} {f(r * .4)} {f(r * .15)} {f(r * .65)}" stroke="{hair}" stroke-width="{f(r * .3)}" fill="none" stroke-linecap="round"/>')


def skier(c: str, pants: str) -> str:
    """A skier carving down a slope, facing right, on the slope's own axis, drawn like the people
    of people.py: shaded tapered legs bent at the knee, ski boots with buckles, a zipped jacket with
    a collar and creases, a bent arm and glove on the pole, a profile face under a shaded helmet with
    mirrored goggles; skis with bindings and raised tips, snow spraying behind."""
    import people as PE  # noqa: PLC0415

    jd = _blend(c, "#000000", .38)
    pd = _blend(pants, "#000000", .38)
    gj, gp = PE._grad(c), PE._grad(pants)
    o = ('<path d="M-22 1q-4 -2 -6 1M-20 2q-5 0 -8 4M-24 -2q-3 -3 -7 -1" stroke="#ffffff" stroke-width="2" opacity="0.8" stroke-linecap="round" fill="none"/>'
         '<path d="M-18 0H20q4 0 5 -4" stroke="#1e1e26" stroke-width="2" fill="none" stroke-linecap="round"/>'
         '<path d="M-14 3H22q4 0 5 -4" stroke="#c8102e" stroke-width="1.6" fill="none" stroke-linecap="round"/><path d="M-14 2.4H20" stroke="#fff" stroke-width=".4" opacity=".5"/>'
         '<path d="M-3 -1h10M5 2h10" stroke="#5a5a64" stroke-width="1.4"/>')
    # far leg, then near leg: ankle, knee, hip
    for (ax, ay), (kx, ky), (hx, hy), shade in (((2, -4), (7, -15), (5, -24), True), ((10, -2), (15, -13), (9, -24), False)):
        o += (f'<path d="{PE._limb([(ax, ay), (kx, ky), (hx, hy)], [1.5, 1.9, 2.4])}" fill="{pd if shade else "url(#" + gp + ")"}" stroke="{_blend(pants, "#000000", .5)}" stroke-width=".3"/>'
              f'<path d="M{f(kx - 1.6)} {f(ky - .6)}q1.4 1.4 3 .6" stroke="{pd}" stroke-width=".35" fill="none"/>'
              f'<path d="M{f(ax - 2.6)} {f(ay + 2.2)}h6.4l.6 -3.4q-1 -3 -3.6 -3.6l-3.6 .6z" fill="#2a2a34"/><path d="M{f(ax - 2)} {f(ay - 1)}h4.6M{f(ax - 1.6)} {f(ay - 2.6)}h4" stroke="#8a8a96" stroke-width=".5"/>')
    # torso: a quilted jacket leaning into the turn, zip and collar
    o += (f'<path d="M3 -20C3 -28 9 -35 17 -36L22 -33C19 -30 16 -24 13 -18C9 -16 5 -17 3 -20Z" fill="url(#{gj})" stroke="{_blend(c, "#000000", .5)}" stroke-width=".3"/>'
          f'<path d="M6 -26q4 1 8 -1M9 -31q4 1 7 -1" stroke="{jd}" stroke-width=".35" fill="none"/><path d="M13 -18L19 -32" stroke="{jd}" stroke-width=".6"/>'
          f'<path d="M16 -36q4 -1 6 2l-2 2q-2 -2 -4 -1z" fill="{_blend(c, "#ffffff", .3)}"/>')
    # poles and arm: shoulder, elbow, glove on the grip
    o += '<path d="M17 -30L9 -22L-6 -10M19 -28L12 -19L-2 -6" stroke="#4a4a56" stroke-width="1" fill="none"/><ellipse cx="-5" cy="-10" rx="2" ry=".8" fill="#4a4a56"/><ellipse cx="-1" cy="-6" rx="2" ry=".8" fill="#4a4a56"/>'
    o += f'<path d="{PE._limb([(18, -32), (17, -25), (12, -20)], [2, 1.6, 1.3])}" fill="url(#{gj})" stroke="{_blend(c, "#000000", .5)}" stroke-width=".3"/>'
    o += '<path d="M10.4 -21.6q2 -1.6 3.4 0q.4 1.8 -1.4 2.6q-2.4 .4 -2 -2.6z" fill="#1e1e26"/><path d="M11.4 -21.4l2 1" stroke="#4a4a56" stroke-width=".3"/>'
    o += _profile_head(22, -38, 4.6, "#f0c8a0", "#5a3a22", PE)
    # helmet with a sheen and a stripe, goggles with their strap and a mirrored lens
    o += (f'<path d="M17 -38.4C16.6 -44 21 -45 23.6 -44.6C27.6 -44 28 -40.4 27.4 -39.2L17.2 -37.6Z" fill="{c}" stroke="{jd}" stroke-width=".3"/>'
          f'<path d="M18.6 -41.4q3.6 -2.6 7.6 -.6" stroke="#ffffff" stroke-width="1" fill="none"/><path d="M18 -40q1 -3 4 -3.6" stroke="#fff" stroke-width=".5" opacity=".4" fill="none"/>'
          f'<path d="M17.4 -38.4L22 -38.6" stroke="#1e1e26" stroke-width="1.1"/>'
          f'<path d="M21.6 -39.4h5.6q.8 1.4 0 2.8h-5.6z" fill="url(#goggle)"/><path d="M22.4 -38.6h3" stroke="#fff" stroke-width=".5" opacity=".8"/>')
    return o


def sledge_kids(coat1: str, coat2: str, hat1: str, hat2: str) -> str:
    """Two children on a wooden sledge sliding right, drawn like the people of people.py: curled
    runners, slats and a rope; the front child with legs out and mittens on the rope, the second
    hugging them; shaded quilted coats, profile faces with eyes, noses and smiles, knitted bobble
    hats, scarves flying behind."""
    import people as PE  # noqa: PLC0415

    g1, g2 = PE._grad(coat1), PE._grad(coat2)
    o = ('<path d="M-24 0H18q8 0 8 -7q0 -3 -3 -3" stroke="#7a5030" stroke-width="2" fill="none" stroke-linecap="round"/>'
         '<path d="M-20 -1v-4M-6 -1v-4M8 -1v-4" stroke="#7a5030" stroke-width="1.6"/>'
         '<path d="M-24 -8H18l3 3H-24z" fill="#c8884c"/><path d="M-22 -6.6H17" stroke="#9a6030" stroke-width=".6"/><path d="M-24 -8H18" stroke="#e0aa6c" stroke-width=".5"/>'
         '<path d="M20 -8q4 -8 -6 -16" stroke="#8a6a4a" stroke-width=".8" fill="none"/>')
    # front child: legs out, boots, coat, arm to the rope
    o += (f'<path d="{PE._limb([(2, -9), (10, -10), (16, -11)], [2.2, 1.9, 1.6])}" fill="url(#{PE._grad("#2a3a5a")})" stroke="#141c2e" stroke-width=".3"/>'
          f'<path d="M15 -13.6h4q2 0 2 2.6v1.6h-6z" fill="#3a2a20"/><path d="M15 -10h6" stroke="#ece4d6" stroke-width=".8"/>'
          f'<path d="M-3 -8C-4 -17 -1 -23 4 -24C9 -23 11 -17 10 -8Z" fill="url(#{g1})" stroke="{_blend(coat1, "#000000", .5)}" stroke-width=".3"/>'
          f'<path d="M-1 -13q5 1.4 10 0M0 -18q4 1 8 0" stroke="{_blend(coat1, "#000000", .3)}" stroke-width=".35" fill="none"/>'
          f'<path d="{PE._limb([(7, -20), (11, -18), (14, -22)], [1.6, 1.4, 1.2])}" fill="url(#{g1})" stroke="{_blend(coat1, "#000000", .5)}" stroke-width=".3"/>'
          f'<circle cx="14.6" cy="-22.4" r="1.8" fill="#e8384a"/><path d="M13.4 -23.4q1.4 -.4 2.4 .6" stroke="#fff" stroke-width=".3" opacity=".5" fill="none"/>')
    o += _profile_head(4, -28, 4.8, "#f2c8a0", "#6a3a1a", PE)
    o += (f'<path d="M-1.4 -31.2C-1.6 -36.8 9.6 -36.8 9.4 -31.2z" fill="{hat1}"/>' + "".join(f'<path d="M{-.6 + k * 1.6} -31.6q.1 -1.6 .3 -2.8" stroke="{_blend(hat1, "#000000", .25)}" stroke-width=".35" fill="none"/>' for k in range(6))
          + f'<path d="M-1.6 -31.6h11.2v1.6h-11.2z" fill="{_blend(hat1, "#000000", .2)}"/><circle cx="4" cy="-36.8" r="2" fill="#f4efe6"/>'
          f'<path d="M1 -23q-8 -2 -14 2q2 1 4 1l-2 3q5 -2 12 -4z" fill="#e8384a"/><path d="M-11 -20.4l-2 3" stroke="#b82a3a" stroke-width=".4"/>')
    # second child hugging the first
    o += (f'<path d="M-16 -8C-17 -16 -14 -22 -10 -23C-5 -22 -3 -16 -4 -8Z" fill="url(#{g2})" stroke="{_blend(coat2, "#000000", .5)}" stroke-width=".3"/>'
          f'<path d="M-15 -13q5 1.4 10 0" stroke="{_blend(coat2, "#000000", .3)}" stroke-width=".35" fill="none"/>'
          f'<path d="{PE._limb([(-7, -18), (-2, -17), (1, -18)], [1.5, 1.3, 1.1])}" fill="url(#{g2})" stroke="{_blend(coat2, "#000000", .5)}" stroke-width=".3"/>'
          f'<circle cx="1.6" cy="-18" r="1.6" fill="#f2a516"/>')
    o += _profile_head(-10, -26.6, 4.5, "#e2b088", "#3a2416", PE)
    o += (f'<path d="M-14.8 -29.6C-15 -35 -5 -35 -5.2 -29.6z" fill="{hat2}"/>' + "".join(f'<path d="M{-14.2 + k * 1.6} -30q.1 -1.5 .3 -2.6" stroke="{_blend(hat2, "#000000", .25)}" stroke-width=".35" fill="none"/>' for k in range(6))
          + f'<path d="M-15 -30h10v1.5h-10z" fill="{_blend(hat2, "#000000", .2)}"/><circle cx="-10" cy="-34.8" r="1.8" fill="#f4efe6"/>'
          f'<path d="M-13 -22q-7 -1 -12 3q2 .6 4 .4l-1.6 2.6q4 -2 10 -4z" fill="#3a8a4a"/>')
    return o


def winter(dark: bool) -> str:
    k = "d" if dark else "l"
    defs, p = [lin("goggle", [(0, "#ffd04a"), (.5, "#ff8a2a"), (1, "#c84a8a")], x2=1, y2=1)], []
    if dark:
        defs.append(lin("aur" + k, [(0, "#5cf0b0"), (.5, "#4ac8d8"), (1, "#8a6cf0")], x2=1, y2=0))
        p.append(stars(90, 101, "#ffffff", 300, twinkles=lambda x, y: y < 140))
        p.append(f'<path d="M{X0} 150C-200 90 -60 160 0 120C150 60 300 150 450 90C560 50 640 110 720 70L720 130C640 170 560 110 450 150C300 210 150 120 0 180C-80 210 -220 140 {X0} 200Z" '
                 f'fill="url(#aur{k})" opacity="0.2"/>')
        p.append(moon(620, 66, 20, "#eef2fb", "#dfe8ff"))
        mt, mt2, cap, ground, ground2, shadow = "#2e3d55", "#3a4a63", "#c8d4e4", "#cdd8e6", "#b6c4d6", "#9fb0c6"
        pine, pine2 = "#1d3b33", "#24493f"
    else:
        p.append(cloud(-160, 60, .8, "#ffffff", .75, 24, 85) + cloud(160, 70, .9, "#ffffff", .8, 24, 80))
        mt, mt2, cap, ground, ground2, shadow = "#9fb3c8", "#b7c8da", "#ffffff", "#ffffff", "#eef3f9", "#d6e1ee"
        pine, pine2 = "#2f5e4e", "#3b6e5c"
    # mountains: a hazy far range, then the high massif on the right and lower peaks on the left
    haze = "#dfe9f3" if not dark else "#16243a"
    snow_m, snow_far = ("#ffffff", "#f2f6fb") if not dark else ("#c8d4e4", "#8a9ab4")
    p.append(massif(X0, 720, 300, [(-280, 236), (-200, 262), (-90, 226), (20, 268), (120, 240), (240, 276), (330, 232), (420, 270), (520, 220), (640, 250)],
                    108, _blend(mt2, haze, .4), snow_far, 262, .06 if not dark else .12))
    p.append(massif(X0, 200, 330, [(-300, 250), (-220, 286), (-120, 228), (-20, 296), (60, 258)], 109, mt2, snow_m, 280, .12 if not dark else .2))
    p.append(massif(300, 720, 330, [(420, 190), (480, 236), (560, 146), (620, 204), (660, 182), (720, 224)], 110, mt, snow_m, 236, .16 if not dark else .26))
    # snowy hills and two rows of spruce
    p.append(f'<path d="{ridge(336, 12, 5, 102)}" fill="{big(ground2)}"/>')
    line = (350, 10, 6, 104)
    sky = "#dfe9f3" if not dark else "#16243a"
    far_p = ["#5d7f78", "#668a82"] if not dark else ["#1c3530", "#203a35"]
    near_p = [pine, pine2, "#284f43" if not dark else "#18332b"]
    p.append(treeline(lambda x: ridge_y(336, 12, 5, 102, x) + 2, X0 - 10, 730, far_p, 103, 16, 26, kind="conifer", haze=sky, haze_t=.45, snow=cap))
    p.append(f'<path d="{ridge(*line)}" fill="{ground2}"/>')
    p.append(treeline(lambda x: ridge_y(*line, x) + 2, X0 - 10, 730, near_p, 106, 20, 34, kind="conifer", haze=sky, haze_t=.15, snow=cap))
    p.append(f'<path d="{ridge(392, 10, 5, 105)}" fill="{big(ground)}"/>')
    p.append(f'<path d="M{X0} 428C-200 420 -100 436 0 430C200 412 360 440 520 424C620 414 680 430 720 424" stroke="{shadow}" stroke-width="10" fill="none" opacity="0.5"/>')
    # chalet with a lit window and a smoking chimney
    cx, cy = 540, 398
    wall, roof, win = ("#8a5a36", "#6a3a26", "#ffd56a") if not dark else ("#5a3a24", "#3e2418", "#ffcf5c")
    p.append(f'<ellipse cx="{cx}" cy="{cy + 4}" rx="56" ry="6" fill="#000" opacity="0.10"/>'
             f'<rect x="{cx - 40}" y="{cy - 44}" width="80" height="44" fill="{wall}"/>'
             f'<path d="{"".join(f"M{cx - 40} {cy - 40 + i * 8}h80" for i in range(5))}" stroke="#000" stroke-opacity="0.15"/>'
             f'<rect x="{cx + 12}" y="{cy - 82}" width="10" height="24" fill="#5a4a40"/>'
             f'<path d="M{cx - 52} {cy - 40}L{cx} {cy - 78}L{cx + 52} {cy - 40}Z" fill="{roof}"/>'
             f'<path d="M{cx - 54} {cy - 38}L{cx} {cy - 80}L{cx + 54} {cy - 38}L{cx + 46} {cy - 36}Q{cx + 30} {cy - 46} {cx + 20} {cy - 40}Q{cx} {cy - 50} {cx - 20} {cy - 42}Q{cx - 36} {cy - 46} {cx - 46} {cy - 36}Z" fill="{cap}"/>'
             f'<rect x="{cx - 30}" y="{cy - 32}" width="18" height="16" fill="{win}"/><path d="M{cx - 21} {cy - 32}v16M{cx - 30} {cy - 24}h18" stroke="{wall}" stroke-width="2"/>'
             f'<rect x="{cx + 6}" y="{cy - 30}" width="16" height="30" fill="#4a2e1c"/>'
             f'<circle cx="{cx - 21}" cy="{cy - 24}" r="24" fill="{win}" opacity="{0.18 if dark else 0.08}"/>')
    smoke = "#e6ecf3" if not dark else "#8a97a8"
    defs.append(rad("smoke" + k, [(0, smoke, 1), (.6, smoke, .6), (1, smoke, 0)]))  # soft-edged puffs
    p.append(motion("".join(
        f'<circle cx="{cx + 17 + i * 4}" cy="{cy - 92 - i * 14}" r="{5 + i}" fill="url(#smoke{k})" opacity="{f(.7 - i * .15)}">'
        f'<animate attributeName="cy" values="{cy - 86};{cy - 150}" dur="4s" begin="-{i}s" repeatCount="indefinite"/>'
        f'<animate attributeName="r" values="4;11" dur="4s" begin="-{i}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.8;0" dur="4s" begin="-{i}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cx" values="{cx + 17};{cx + 34}" dur="4s" begin="-{i}s" repeatCount="indefinite"/></circle>' for i in range(4))))
    p.append(pine_tree(650, 410, 70, pine, cap) + pine_tree(694, 418, 52, pine2, cap) + pine_tree(450, 412, 44, pine2, cap))
    # a ski slope on the left: tracks in the snow and two skiers carving down it
    slope = (-200, 384, 160, 470)  # top-left to bottom-right of the run
    p.append(f'<path d="M{X0} 370C-260 368 -160 384 -40 420C60 446 140 466 220 480H{X0}Z" fill="{ground}"/>'
             f'<path d="M{X0} 370C-260 368 -160 384 -40 420C60 446 140 466 220 480" stroke="{shadow}" stroke-width="3" fill="none" opacity="0.6"/>')
    tracks = "M-200 386Q-140 400 -100 410T0 436T100 456T170 472M-180 390Q-120 410 -80 418T20 444T120 466"
    p.append(f'<path d="{tracks}" stroke="{shadow}" stroke-width="1.2" fill="none" opacity="0.9"/>')
    ang = math.degrees(math.atan2(slope[3] - slope[1], slope[2] - slope[0]))
    for i, (c, pants, dur, dl) in enumerate([("#e8384a", "#2a3a5a", 9, 0), ("#3a8ae8", "#1e1e28", 11, 4.5)]):
        x0, y0, x1, y1 = slope
        rest = (x0 + (x1 - x0) * (.35 + i * .3), y0 + (y1 - y0) * (.35 + i * .3))
        p.append(motion(f'<g transform="translate({f(rest[0])} {f(rest[1])})">'
                        f'<animateTransform attributeName="transform" type="translate" values="{x0} {y0};{x1} {y1}" dur="{dur}s" begin="-{dl}s" repeatCount="indefinite"/>'
                        f'<g transform="rotate({f(ang)})"><animateTransform attributeName="transform" type="rotate" values="{f(ang - 6)};{f(ang + 6)};{f(ang - 6)}" dur="1.6s" repeatCount="indefinite"/>'
                        f'<g transform="scale(1.6)">{skier(c, pants)}</g></g></g>'))
    # a sledging mound: two children sliding down, another pulling a sledge back up
    p.append(f'<path d="M190 452Q260 400 330 404Q380 410 420 452Z" fill="{ground}"/><path d="M190 452Q260 400 330 404" stroke="{shadow}" stroke-width="2.4" fill="none" opacity="0.7"/>'
             f'<path d="M268 406Q300 412 330 430T390 448" stroke="{shadow}" stroke-width="1.2" fill="none"/>')
    p.append(motion('<g transform="translate(330 430)"><animateTransform attributeName="transform" type="translate" values="262 408;330 430;400 452;420 456" '
                    'keyTimes="0;0.4;0.85;1" dur="5s" repeatCount="indefinite"/><g transform="rotate(14)">'
                    '<animateTransform attributeName="transform" type="rotate" values="8;20;10;0" keyTimes="0;0.4;0.85;1" dur="5s" repeatCount="indefinite"/>'
                    '<g transform="scale(1.5)">' + sledge_kids("#f2a516", "#8a4ad8", "#e8384a", "#3a8ae8") + '</g></g></g>'))
    # the empty sledge lies on the slope behind the child, its front curl uphill, pulled by a rope
    p.append('<g transform="translate(207 440) rotate(-33)">'
             '<path d="M-11 0H8Q13 0 13 -5" stroke="#6a4428" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
             '<path d="M-7 0V-5M3 0V-5" stroke="#6a4428" stroke-width="1.2"/>'
             '<path d="M-13 -7H10L11 -5H-12Z" fill="#c8884c"/><path d="M-9 -7V-5M-4 -7V-5M1 -7V-5M6 -7V-5" stroke="#9a6236" stroke-width=".5"/></g>')
    import people as PE  # noqa: PLC0415

    p.append(PE.figure(238, 426, 52, "#3aa060", "#2a3a5a", "#f0c8a0", "#6a3a1a", kind="child", pose=("down", (6, -50)), hat="bonnet", hat_color="#f2a516",
                       scarf="#e8384a", shoes="#3a2a20", dark=dark, cast=False,
                       hold=lambda hr, hl, u: f'<path d="M{f(hl[0])} {f(hl[1])}Q{f(hl[0] - 12)} {f(hl[1] + 12)} 212 430" stroke="#8a6a4a" stroke-width=".8" fill="none"/>'))
    # snowman: three packed snowballs lit from the top-left, coal eyes and buttons, a carrot nose,
    # a knitted scarf with fringes, twig arms and a top hat
    sx, sy = 470, 452
    snow = "#ffffff" if not dark else "#d8e2ee"
    defs.append(f'<radialGradient id="ball{k}" cx="0.35" cy="0.3" r="0.75"><stop offset="0" stop-color="#ffffff"/>'
                f'<stop offset="0.6" stop-color="{snow}"/><stop offset="1" stop-color="{shadow}"/></radialGradient>')
    p.append(f'<ellipse cx="{sx + 4}" cy="{sy + 18}" rx="32" ry="5" fill="{shadow}" opacity="0.3"/>'
             f'<circle cx="{sx}" cy="{sy}" r="20" fill="url(#ball{k})"/><circle cx="{sx}" cy="{sy - 29}" r="14.5" fill="url(#ball{k})"/>'
             f'<circle cx="{sx}" cy="{sy - 51}" r="10.5" fill="url(#ball{k})"/>'
             f'<path d="M{sx - 20} {sy + 6}q20 14 40 0" stroke="{snow}" stroke-width="3" fill="none" opacity="0.6"/>'
             f'<path d="M{sx - 13} {sy - 31}l-10 -6l-6 -2M{sx - 23} {sy - 37}l-3 -6M{sx - 23} {sy - 37}l-7 1M{sx + 13} {sy - 31}l10 -8l6 -4M{sx + 23} {sy - 39}l2 -6M{sx + 23} {sy - 39}l7 0" '
             f'stroke="#5a3a22" stroke-width="1.8" stroke-linecap="round" fill="none"/>'
             f'<ellipse cx="{sx}" cy="{sy - 61}" rx="11" ry="2.4" fill="#22222a"/><path d="M{sx - 7} {sy - 61}l1 -14h12l1 14z" fill="#2b2b33"/>'
             f'<path d="M{sx - 6.6} {sy - 66}h13.2v3h-13.2z" fill="#a8102a"/><path d="M{sx - 5} {sy - 74}l.6 8" stroke="#fff" stroke-width=".8" opacity="0.25"/>'
             f'<circle cx="{f(sx - 3.6)}" cy="{sy - 53}" r="1.5" fill="#1a1a22"/><circle cx="{f(sx + 3.6)}" cy="{sy - 53}" r="1.5" fill="#1a1a22"/>'
             f'<path d="M{sx} {sy - 50}l11 2.4l-11 1.6z" fill="#f07a22"/><path d="M{sx + 3} {sy - 49}v2M{sx + 6} {sy - 48.4}v1.4" stroke="#b8501a" stroke-width=".5"/>'
             + "".join(f'<circle cx="{f(sx - 4 + i * 2)}" cy="{f(sy - 45.5 + abs(i - 2) * -.4)}" r=".7" fill="#1a1a22"/>' for i in range(5))
             + f'<path d="M{sx - 12} {sy - 42}q12 6 24 0l1 5q-12 5 -26 0z" fill="#c8102e"/>'
             f'<path d="M{sx + 5} {sy - 38}l3 12l4 -1l-2 -11z" fill="#c8102e"/><path d="M{sx + 8} {sy - 26}l.4 2M{sx + 9.4} {sy - 26.4}l.4 2M{sx + 10.8} {sy - 26.8}l.4 2" stroke="#c8102e" stroke-width=".7"/>'
             f'<path d="M{sx - 11} {sy - 40}h22M{sx - 10} {sy - 38.6}h20" stroke="#fff" stroke-width=".6" opacity="0.4"/>'
             f'<circle cx="{sx}" cy="{sy - 28}" r="1.9" fill="#1a1a22"/><circle cx="{sx}" cy="{sy - 20}" r="1.9" fill="#1a1a22"/><circle cx="{sx}" cy="{sy - 4}" r="2" fill="#1a1a22"/>')
    # falling snow
    r = random.Random(107)
    flake_fill = "#ffffff" if dark else "#a9c3dc"
    p.append("".join(falling(f'<circle r="{f(r.uniform(1.2, 3))}" fill="{flake_fill}" opacity="0.9"/>', r.uniform(X0, 740), r.uniform(-40, 40),
                             r.uniform(10, 18), r.uniform(0, 18), spin=False) for _ in range(56)))
    return svg("".join(p), "".join(defs))


# ----------------------------------------------------------------------------- New Year
def newyear(dark: bool) -> str:
    p = []
    cols = ["#ffd34d", "#ff5a8a", "#6fc3ff", "#9df27a", "#c99bff"] if dark else ["#f2b12a", "#e8437a", "#3d8ee8", "#45b35a", "#8b5fd6"]
    if dark:
        p.append(stars(60, 121, "#ffffff", 260))
        b1, b2, b3, win, river = "#1a1840", "#110f2e", "#07061a", "#ffd56a", "#0d0c26"
    else:
        b1, b2, b3, win, river = "#8d84b8", "#6a6198", "#463e72", "#ffe08a", "#5d5690"
    # fireworks: a rising trail, then a burst of dotted trails that open, droop under gravity and fade,
    # with a soft flash (a gradient) behind; peonies have a second colour inside, willows hang gold
    for i, (x, y, rr, n, dl, kind) in enumerate([(580, 110, 58, 26, 0, "peony"), (520, 210, 42, 20, 1.1, "ring"), (670, 200, 46, 22, 2.2, "willow"),
                                                 (530, 70, 32, 16, 1.7, "peony"), (660, 76, 38, 18, .5, "ring"), (-120, 130, 42, 20, 2.6, "willow"),
                                                 (160, 80, 36, 18, 1.4, "peony")]):
        c = cols[i % len(cols)]
        c2 = cols[(i + 2) % len(cols)]
        if kind == "willow":
            c = "#ffd98a" if dark else "#e8a23a"
        trails, tips, inner = [], [], []
        for j in range(n):
            a = j * 2 * math.pi / n + (i * .3)
            ex, ey = math.cos(a) * rr, math.sin(a) * rr
            droop = rr * (.55 if kind == "willow" else .18)
            trails.append(f"M{f(ex * .12)} {f(ey * .12)}Q{f(ex * .7)} {f(ey * .7 - droop * .2)} {f(ex)} {f(ey + droop)}")
            tips.append(f"M{f(ex)} {f(ey + droop)}h.1")
            if kind == "peony":
                inner.append(f"M{f(ex * .45)} {f(ey * .45 + droop * .2)}h.1")
        g = f"fw{i}{'d' if dark else 'l'}"
        burst = (f'<path d="{"".join(trails)}" stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="0.1 3.2" fill="none"/>'
                 f'<path d="{"".join(trails)}" stroke="{c}" stroke-width=".5" fill="none" opacity="0.5"/>'
                 f'<path d="{"".join(tips)}" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>'
                 + (f'<path d="{"".join(inner)}" stroke="{c2}" stroke-width="2.4" stroke-linecap="round"/>' if inner else ""))
        animated = (f'<g transform="translate({x} {y})">'
                    f'<radialGradient id="{g}"><stop offset="0" stop-color="{c}" stop-opacity="0.35"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                    f'<path d="M0 {340 - y}V0" stroke="{c}" stroke-width="1.5" stroke-dasharray="1 5" stroke-linecap="round" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0.8;0;0" keyTimes="0;0.15;0.25;1" dur="3.4s" begin="-{dl}s" repeatCount="indefinite"/></path>'
                    f'<circle r="{f(rr * 1.4)}" fill="url(#{g})" opacity="0"><animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.25;0.33;0.7" dur="3.4s" begin="-{dl}s" repeatCount="indefinite"/></circle>'
                    f'<g opacity="{0 if LAYER == "motion" else 1}"><animateTransform attributeName="transform" type="scale" values="0.1;0.1;1;1.08" keyTimes="0;0.25;0.5;1" dur="3.4s" begin="-{dl}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.25;0.4;1" dur="3.4s" begin="-{dl}s" repeatCount="indefinite"/>{burst}</g></g>')
        p.append(motion(animated))

    def skyline(base, hmin, hmax, wmin, wmax, color, lit, seed, front=False):
        """A row of buildings with lit windows. Only the front row twinkles: a twinkling window in
        the motion layer is drawn over everything, so it must not sit behind another building."""
        rr = random.Random(seed)
        x, blocks, aerials, beacons, lit_on, lit_dim, live, edges, lit_cool = X0 - 10, [], [], [], [], [], [], [], []
        while x < 730:
            w, h = rr.uniform(wmin, wmax), rr.uniform(hmin, hmax)
            blocks.append(f"M{_n(x)} {_n(base - h)}h{_n(w)}v{_n(h + 2)}h{_n(-w)}z")
            top, kind = base - h, rr.random()
            if kind < .2 and w > 22:  # setback tower
                blocks.append(f"M{_n(x + w * .2)} {_n(top - h * .25)}h{_n(w * .6)}v{_n(h * .25 + 1)}h{_n(-w * .6)}z")
                top -= h * .25
            elif kind < .32:  # pointed roof
                blocks.append(f"M{_n(x)} {_n(top + 1)}L{_n(x + w / 2)} {_n(top - w * .5)}L{_n(x + w)} {_n(top + 1)}z")
            elif kind < .42:  # dome
                blocks.append(f"M{_n(x + w * .15)} {_n(top + 1)}a{_n(w * .35)} {_n(w * .3)} 0 0 1 {_n(w * .7)} 0z")
            elif kind < .55:  # water tank on the roof
                blocks.append(f"M{_n(x + w * .6)} {_n(top)}v-3h6v3zM{_n(x + w * .6 - 1)} {_n(top - 3)}h8l-4 -4z")
            edges.append(f"M{_n(x + 1)} {_n(top + 1)}V{_n(base)}")
            if rr.random() < .2:
                ax, ay = x + w / 2, base - h - 18
                aerials.append(f"M{_n(ax)} {_n(ay)}v18")
                beacon = f'<circle cx="{_n(ax)}" cy="{_n(ay)}" r="1.6" fill="#ff4d4d">'
                if front:
                    live.append(beacon + twinkle(1.4, rr.uniform(0, 1.4), .1) + "</circle>")
                else:
                    beacons.append(beacon + "</circle>")
            if lit:
                for wy in range(int(base - h + 6), int(base - 6), 9):
                    for wx in range(int(x + 4), int(x + w - 6), 7):
                        if rr.random() < lit:
                            if front and rr.random() < .15:
                                live.append(f'<rect x="{wx}" y="{wy}" width="3" height="4" fill="{win}">{twinkle(rr.uniform(2, 6), rr.uniform(0, 6), .2)}</rect>')
                            else:
                                (lit_on if rr.random() < .6 else lit_dim if rr.random() < .7 else lit_cool).append(f"M{wx} {wy}h3v4h-3z")
            x += w + rr.uniform(0, 3)
        out = f'<path d="{"".join(blocks)}" fill="{color}"/><path d="{"".join(edges)}" stroke="{_blend(color, "#ffffff", .12)}" stroke-width="1.6"/>'
        if aerials:
            out += f'<path d="{"".join(aerials)}" stroke="{color}" stroke-width="2"/>'
        if lit_on:
            out += f'<path d="{"".join(lit_on)}" fill="{win}"/>'
        if lit_dim:
            out += f'<path d="{"".join(lit_dim)}" fill="{win}" opacity="0.65"/>'
        if lit_cool:
            out += f'<path d="{"".join(lit_cool)}" fill="#cfe8ff" opacity="0.8"/>'
        return out + "".join(beacons) + (motion("".join(live)) if live else "")

    p.append(skyline(380, 40, 110, 20, 40, b1, 0, 124))
    p.append(skyline(400, 30, 90, 18, 34, b2, .2, 125))
    p.append(f'<rect x="{X0}" y="420" width="{W - X0}" height="60" fill="{big(river)}"/>')
    p.append(skyline(424, 16, 60, 24, 46, big(b3), .3, 126, front=True))
    # the city lights mirrored in the river: broken vertical streaks fading with depth
    rr = random.Random(128)
    streaks = "".join(f"M{_n(x)} {_n(428 + rr.uniform(0, 4))}v{_n(rr.uniform(6, 18))}m0 {_n(rr.uniform(2, 5))}v{_n(rr.uniform(3, 8))}"
                      for x in [rr.uniform(X0, W) for _ in range(90)])
    p.append(f'<path d="{streaks}" stroke="{win}" stroke-width="2" opacity="0.28" stroke-linecap="round"/>'
             f'<path d="M{X0} 426H{W}" stroke="{win}" stroke-width="1" opacity="0.15"/>')
    rr = random.Random(127)
    p.append(motion("".join(f'<path d="M{_n(x)} {_n(y)}h{_n(rr.uniform(8, 24))}" stroke="{rr.choice(cols + [win, win])}" stroke-width="1.6" stroke-linecap="round" opacity="0.6">'
                            f'{twinkle(rr.uniform(1.5, 3), rr.uniform(0, 3), .1)}</path>'
                            for x, y in [(rr.uniform(X0, W), rr.uniform(432, 476)) for _ in range(50)])))
    r = random.Random(123)
    p.append("".join(falling(f'<rect x="-2.5" y="-4" width="5" height="8" rx="1" fill="{r.choice(cols)}"/>', r.uniform(380, 740), r.uniform(-60, 20),
                             r.uniform(7, 11), r.uniform(0, 11)) for _ in range(22)))
    return svg("".join(p))


# ----------------------------------------------------------------------------- birthday
def birthday(dark: bool) -> str:
    cols = ["#e8437a", "#f2b12a", "#3d8ee8", "#45b35a", "#8b5fd6", "#f07a3a"] if not dark else ["#ff6f9c", "#ffc94e", "#6fb6ff", "#6fd08a", "#b896ff", "#ff9a5a"]
    p, defs = [], []
    k = "d" if dark else "l"
    # indoors: a papered wall, a window on the sky, a wooden floor, a skirting board
    wall, wall2, floor, floor2, skirt = (("#f6e6dc", "#efd8cc", "#c8935e", "#b47e4c", "#ffffff") if not dark
                                         else ("#3a2e44", "#33283c", "#5a3e2c", "#4c3424", "#d8d0e0"))
    p.append(f'<rect x="{X0}" y="0" width="{W - X0}" height="400" fill="{big(wall)}"/>')
    p.append(f'<path d="{"".join(f"M{x} 0v400" for x in range(X0, W, 18))}" stroke="{wall2}" stroke-width="7"/>')  # striped wallpaper
    wx, wy, ww, wh = 140, 120, 150, 170  # window
    sky_a, sky_b = ("#a8d4f0", "#e4f2fb") if not dark else ("#0c1430", "#1e2a52")
    defs.append(lin("win" + k, [(0, sky_a), (1, sky_b)]))
    p.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="url(#win{k})"/>')
    if dark:
        r0 = random.Random(141)
        p.append('<g fill="#ffffff">' + "".join(f'<circle cx="{_n(r0.uniform(wx + 4, wx + ww - 4))}" cy="{_n(r0.uniform(wy + 4, wy + wh * .6))}" r="{f(r0.uniform(.5, 1.3))}"/>' for _ in range(24)) + "</g>"
                 f'<circle cx="{wx + ww - 40}" cy="{wy + 40}" r="14" fill="#f6ecc8"/>')
    else:
        p.append(f'<path d="M{wx + 20} {wy + 60}a12 12 0 0 1 22 -6a14 14 0 0 1 26 4a9 9 0 0 1 4 16h-48a8 8 0 0 1 -4 -14z" fill="#ffffff" opacity="0.9"/>')
    p.append(f'<path d="M{wx} {wy + wh}c20 -30 50 -40 80 -36c30 4 50 -6 70 -20v56z" fill="{"#7ab062" if not dark else "#1e3326"}"/>')  # garden outside
    frame = "#ffffff" if not dark else "#c8c0d0"
    p.append(f'<path d="M{wx} {wy}h{ww}v{wh}h{-ww}zM{wx + ww / 2} {wy}v{wh}M{wx} {wy + wh * .45}h{ww}" stroke="{frame}" stroke-width="6" fill="none"/>'
             f'<rect x="{wx - 12}" y="{wy + wh}" width="{ww + 24}" height="8" fill="{frame}"/>'
             f'<path d="M{wx - 30} {wy - 14}h{ww + 60}" stroke="#6a4a30" stroke-width="3"/>')
    curtain = "#c84a6a" if not dark else "#7a3448"
    for side in (-1, 1):
        cx0 = wx - 26 if side < 0 else wx + ww + 26
        p.append(f'<path d="M{cx0 - 18} {wy - 14}h36c-6 60 -2 140 {side * -10} 200l-26 6c-4 -70 -10 -140 -10 -206z" fill="{curtain}"/>'
                 f'<path d="M{cx0 - 8} {wy - 12}c-2 60 0 140 -4 200M{cx0 + 6} {wy - 12}c0 60 2 140 -2 200" stroke="#000" stroke-width="2" opacity="0.12" fill="none"/>')
    p.append(f'<rect x="-120" y="170" width="70" height="54" fill="#8a6a48"/><rect x="-114" y="176" width="58" height="42" fill="{"#d8e8c8" if not dark else "#3a4a3a"}"/>'
             f'<path d="M-114 218l18 -20l12 12l10 -8l18 16z" fill="{"#7ab062" if not dark else "#2a4a32"}"/>')  # a framed picture
    # floor boards in perspective, a skirting board
    p.append(f'<path d="M{X0} 400H{W}V480H{X0}Z" fill="{big(floor)}"/>')
    p.append(f'<path d="{"".join(f"M{x} 400L{f(x + (x - 180) * .9)} 480" for x in range(X0, W + 200, 40))}M{X0} 424H{W}M{X0} 452H{W}" stroke="{floor2}" stroke-width="1.4"/>')
    p.append(f'<rect x="{X0}" y="392" width="{W - X0}" height="10" fill="{skirt}"/><path d="M{X0} 392H{W}" stroke="#000" stroke-opacity="0.08"/>')
    # bunting garlands, swaying
    for gi, (y0, sag, x0, x1) in enumerate([(14, 46, 470, 740), (70, 34, 520, 740)]):
        n = 9
        pts = [(x0 + (x1 - x0) * i / n, y0 + sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        flags = []
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            mx, my = (ax + bx) / 2, (ay + by) / 2
            flags.append(f'<path d="M{f(ax + 3)} {f(ay + 1)}L{f(bx - 3)} {f(by + 1)}L{f(mx)} {f(my + 24)}Z" fill="{cols[(i + gi * 2) % len(cols)]}"/>'
                         f'<path d="M{f(ax + 3)} {f(ay + 1)}L{f(mx)} {f(my + 24)}L{f(mx - 2)} {f(my + 20)}Z" fill="#000" opacity="0.08"/>')
        line = "M" + " ".join(f"{f(x)} {f(y)}" for x, y in pts)
        p.append(motion(f'<g><animateTransform attributeName="transform" type="rotate" values="-0.8 {x1} {y0};0.8 {x1} {y0};-0.8 {x1} {y0}" dur="{5 + gi}s" repeatCount="indefinite"/>'
                        f'<path d="{line}" stroke="{"#8a7060" if not dark else "#b9a8c8"}" stroke-width="1.4" fill="none"/>{"".join(flags)}</g>'))
    if dark:  # fairy lights along the lower garland
        r = random.Random(143)
        p.append(motion("".join(f'<circle cx="{f(500 + i * 24)}" cy="{f(150 + 16 * math.sin(i / 2))}" r="3" fill="{cols[i % 6]}">{twinkle(r.uniform(1, 2), r.uniform(0, 2), .2)}</circle>'
                                f'<circle cx="{f(500 + i * 24)}" cy="{f(150 + 16 * math.sin(i / 2))}" r="9" fill="{cols[i % 6]}" opacity="0.15"/>' for i in range(10))))
    string = "#9a8a80" if not dark else "#a89bb8"

    def balloon(x, y, c, s, dl):
        g = f"bal{k}{_n(x)}"
        return motion(f'<g><radialGradient id="{g}" cx="0.35" cy="0.3" r="0.75"><stop offset="0" stop-color="{_blend(c, "#ffffff", .45)}"/>'
                      f'<stop offset="0.5" stop-color="{c}"/><stop offset="1" stop-color="{_blend(c, "#000000", .3)}"/></radialGradient>'
                      f'<animateTransform attributeName="transform" type="translate" values="0 0;2 -6;0 0" dur="{f(4 + s)}s" begin="-{dl}s" repeatCount="indefinite"/>'
                      f'<path d="M{x} {f(y + 34 * s)}q-6 30 4 60q8 30 -2 70" stroke="{string}" stroke-width="1" fill="none"/>'
                      f'<path d="M{x} {f(y - 32 * s)}C{f(x + 30 * s)} {f(y - 32 * s)} {f(x + 28 * s)} {f(y + 18 * s)} {x} {f(y + 32 * s)}C{f(x - 28 * s)} {f(y + 18 * s)} {f(x - 30 * s)} {f(y - 32 * s)} {x} {f(y - 32 * s)}Z" fill="url(#{g})"/>'
                      f'<path d="M{f(x - 4 * s)} {f(y + 36 * s)}h{f(8 * s)}l{f(-4 * s)} {f(-6 * s)}z" fill="{_blend(c, "#000000", .2)}"/>'
                      f'<ellipse cx="{f(x - 10 * s)}" cy="{f(y - 16 * s)}" rx="{f(3.4 * s)}" ry="{f(7 * s)}" transform="rotate(25 {f(x - 10 * s)} {f(y - 16 * s)})" fill="#fff" opacity="0.55"/></g>')
    for (x, y, ci, s, dl) in [(560, 200, 0, 1.0, 0), (612, 170, 2, 1.1, 1), (664, 210, 1, .95, 2), (590, 250, 4, .85, 1.5), (640, 260, 3, .9, .5), (690, 150, 5, .8, 2.5)]:
        p.append(balloon(x, y, cols[ci], s, dl))
    # cake with flickering candles
    cx, cy = 520, 382
    cloth, cloth2, wood = ("#ffffff", "#e4e8ee", "#8a5a36") if not dark else ("#d8d2e0", "#aaa2b8", "#5a3a24")
    p.append(f'<ellipse cx="{cx}" cy="432" rx="100" ry="8" fill="#000" opacity="0.16"/>'
             f'<path d="M{cx - 74} 430v-52M{cx + 74} 430v-52" stroke="{wood}" stroke-width="4"/>'
             f'<path d="M{cx - 92} {cy + 2}h184l4 26' + "q-8 5 -16 0" * 12 + f'l4 -26z" fill="{cloth}"/>'
             f'<path d="M{cx - 92} {cy + 2}h184l2 6h-188z" fill="{cloth2}"/>'
             + "".join(f'<path d="M{cx - 76 + i * 16} {cy + 9}q1 10 -1 19" stroke="{cloth2}" stroke-width="1.2" fill="none"/>' for i in range(10)))
    cream = "#fff6ec" if not dark else "#e8dccf"
    p.append(f'<ellipse cx="{cx}" cy="{cy + 2}" rx="62" ry="8" fill="#000" opacity="0.12"/>'
             f'<ellipse cx="{cx}" cy="{cy - 2}" rx="58" ry="7" fill="{"#d9d4cf" if not dark else "#8a8090"}"/>'
             f'<rect x="{cx - 44}" y="{cy - 40}" width="88" height="36" rx="4" fill="#f4a3b8"/>'
             f'<rect x="{cx - 44}" y="{cy - 26}" width="88" height="6" fill="{cream}"/>'
             f'<path d="M{cx - 44} {cy - 40}h88v6' + "q-6 8 -11 0" * 8 + f'z" fill="{cream}"/>'
             f'<rect x="{cx - 30}" y="{cy - 66}" width="60" height="26" rx="4" fill="#8fd3c8"/>'
             f'<path d="M{cx - 30} {cy - 66}h60v5' + "q-5 7 -10 0" * 6 + f'z" fill="{cream}"/>'
             + "".join(f'<circle cx="{cx - 36 + i * 12}" cy="{cy - 14}" r="2" fill="{cols[i % 6]}"/>' for i in range(7)))
    for i, dx in enumerate([-16, 0, 16]):
        x = cx + dx
        p.append(f'<rect x="{x - 2}" y="{cy - 84}" width="4" height="18" rx="1" fill="{cols[i + 1]}"/>'
                 f'<path d="M{x - 2} {cy - 80}l4 -2M{x - 2} {cy - 74}l4 -2" stroke="#fff" stroke-width="1"/>')
        p.append(motion(f'<circle cx="{x}" cy="{cy - 92}" r="9" fill="#ffd25a" opacity="0.2">{twinkle(.8, i * .3, .5)}</circle>'
                        f'<g transform="translate({x} {cy - 89})"><path d="M0 -9q4 5 0 9q-4 -4 0 -9z" fill="#ffb02e">'
                        f'<animateTransform attributeName="transform" type="skewX" values="0;6;-4;0" dur="0.9s" begin="-{f(i * .3)}s" repeatCount="indefinite"/></path>'
                        '<path d="M0 -6q2 3 0 5q-2 -2 0 -5z" fill="#fff3b0"/></g>'))

    def gift(x, y, w, h, c, rib):
        """A wrapped box seen slightly from above and the left: lit front, shaded side, pale lid."""
        d = w * .35  # depth of the box
        side, top, rib2 = _blend(c, "#000000", .28), _blend(c, "#ffffff", .25), _blend(rib, "#000000", .2)
        return (f'<ellipse cx="{f(x + w / 2 + d / 2)}" cy="{y + 1}" rx="{f(w * .75)}" ry="3" fill="#000" opacity="0.2"/>'
                f'<path d="M{x} {y}v{-h}h{w}v{h}z" fill="{c}"/>'
                f'<path d="M{x + w} {y}v{-h}l{f(d)} {f(-d * .5)}v{h}z" fill="{side}"/>'
                f'<path d="M{x} {y - h}l{f(d)} {f(-d * .5)}h{w}l{f(-d)} {f(d * .5)}z" fill="{top}"/>'
                f'<path d="M{f(x + w / 2 - 3)} {y}v{-h}h6v{h}z" fill="{rib}"/>'
                f'<path d="M{x + w} {f(y - h / 2 - 3)}l{f(d)} {f(-d * .5)}v6l{f(-d)} {f(d * .5)}z" fill="{rib2}"/>'
                f'<path d="M{f(x + w / 2 - 3)} {y - h}l{f(d)} {f(-d * .5)}h6l{f(-d)} {f(d * .5)}zM{x + 2} {f(y - h - d * .25 - 1)}h{w}l{f(d - 4)} 0" fill="{rib}" stroke="{rib}" stroke-width="2"/>'
                f'<path d="M{f(x + w / 2 + d / 2)} {f(y - h - d * .25)}c-12 -14 -20 -2 -9 2zM{f(x + w / 2 + d / 2)} {f(y - h - d * .25)}c12 -14 20 -2 9 2z" fill="{rib}"/>'
                f'<path d="M{f(x + w / 2 + d / 2 - 1)} {f(y - h - d * .25 - 6)}q-4 -3 -6 -1" stroke="#fff" stroke-width=".8" fill="none" opacity="0.5"/>')
    p.append(gift(626, 446, 44, 34, cols[2], cols[1]) + gift(676, 452, 34, 26, cols[4], cols[0]) + gift(400, 450, 30, 22, cols[3], cols[5])
             + gift(-150, 452, 32, 24, cols[0], cols[1]))
    r = random.Random(147)
    p.append("".join(falling(f'<rect x="-2.5" y="-4" width="5" height="8" rx="1" fill="{r.choice(cols)}"/>', r.uniform(400, 740), r.uniform(-60, 20),
                             r.uniform(7, 11), r.uniform(0, 11)) for _ in range(20)))
    for i in range(7):
        x, y = r.uniform(-300, 400), r.uniform(420, 470)
        p.append(f'<path d="M{f(x)} {f(y)}q8 -10 16 0t16 0t16 0" stroke="{cols[i % 6]}" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    return svg("".join(p), "".join(defs))


# ----------------------------------------------------------------------------- shared shapes
def heart(x: float, y: float, s: float) -> str:
    """Path data of a heart centered on (x, y), `s` about half its width, tip down."""
    return (f"M{f(x)} {f(y + s * .9)}C{f(x - s * 1.6)} {f(y - s * .2)} {f(x - s * .6)} {f(y - s * 1.3)} {f(x)} {f(y - s * .4)}"
            f"C{f(x + s * .6)} {f(y - s * 1.3)} {f(x + s * 1.6)} {f(y - s * .2)} {f(x)} {f(y + s * .9)}Z")


def shamrock(s: float, color: str, stem: str, leaves: int = 3) -> str:
    """Heart-shaped leaflets (three, or four for the lucky clover) around the origin, with a curved stem."""
    leaf = heart(0, -s * .9, s * .55)
    angles = (0, 120, 240) if leaves == 3 else (45, 135, 225, 315)
    return (f'<path d="M0 0q{f(s * .2)} {f(s * .8)} {f(s * .7)} {f(s * 1.3)}" stroke="{stem}" stroke-width="{f(max(1, s * .18))}" fill="none" stroke-linecap="round"/>'
            + "".join(f'<path d="{leaf}" transform="rotate({a})" fill="{color}"/>' for a in angles))


def flapping(x: float, y: float, s: float, color: str, path, dx: float, dur: float, delay: float, flap: float = .3) -> str:
    """A flying silhouette crossing the sky (moving layer); `path(up)` draws it wings up or down."""
    up, down = path(True), path(False)
    return motion(f'<g transform="translate({f(x)} {f(y)})"><animateTransform attributeName="transform" type="translate" '
                  f'values="{f(x)} {f(y)};{f(x + dx * .5)} {f(y - 18)};{f(x + dx)} {f(y + 6)};{f(x)} {f(y)}" dur="{f(dur)}s" begin="-{f(delay)}s" repeatCount="indefinite"/>'
                  f'<path transform="scale({s})" d="{up}" fill="{color}"><animate attributeName="d" values="{up};{down};{up}" dur="{flap}s" repeatCount="indefinite"/></path></g>')


def bat(up: bool) -> str:
    w = -9 if up else 5
    return (f"M0 -3C2 -3 3 -1 3 1L14 {w}C11 {w + 4} 9 {w + 6} 9 {w + 8}C7 {w + 6} 5 {w + 7} 4 {w + 8}C3 5 2 4 0 5"
            f"C-2 4 -3 5 -4 {w + 8}C-5 {w + 7} -7 {w + 6} -9 {w + 8}C-9 {w + 6} -11 {w + 4} -14 {w}L-3 1C-3 -1 -2 -3 0 -3Z")


def lantern_glow(x: float, y: float, r: float, color: str, dur: float = 2.4, delay: float = 0) -> str:
    g = f"lg{_n(x)}x{_n(y)}"  # a soft, breathing halo (a gradient: no hard-edged disc)
    return motion(f'<g><radialGradient id="{g}"><stop offset="0" stop-color="{color}" stop-opacity="0.5"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
                  f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#{g})">{twinkle(dur, delay, .45)}</circle></g>')


# ----------------------------------------------------------------------------- Valentine's Day
def heart_curve(t: float) -> tuple[float, float]:
    """The classic heart curve, about 32 x 30 units, centered near the origin, tip down."""
    return 16 * math.sin(t) ** 3, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))


def heart_crown(cx: float, cy: float, scale: float, cols: list[str], seed: int, n: int = 170) -> str:
    """A tree crown shaped like a heart, made of small hearts lit from the top-left.

    cols: [mass, dark, mid, light, highlight]."""
    outline = [heart_curve(i * 2 * math.pi / 48) for i in range(48)]
    d = "M" + "L".join(f"{_n(cx + x * scale)} {_n(cy + y * scale)}" for x, y in outline) + "Z"
    out = [f'<path d="{d}" fill="{big(cols[0])}"/>']
    r = random.Random(seed)
    groups: dict[int, list[str]] = {1: [], 2: [], 3: [], 4: []}
    placed = 0
    while placed < n:
        x, y = r.uniform(-1.2, 1.2), r.uniform(-1.05, 1.25)
        yy = -y  # implicit heart, y up: (x² + y² - 1)³ - x² y³ <= 0
        if (x * x + yy * yy - 1) ** 3 - x * x * yy ** 3 > -0.02:
            continue
        placed += 1
        light = -x * .55 - y * .85 + r.uniform(-.45, .45)
        idx = 1 if light < -.5 else 2 if light < .1 else 3 if light < .6 else 4
        groups[idx].append(heart(cx + x * scale * 15, cy + y * scale * 13 - scale * 2, r.uniform(3.6, 6.2) * scale / 4))
    out += [f'<path d="{"".join(g)}" fill="{cols[i]}"/>' for i, g in groups.items() if g]
    return "".join(out)


def valentine(dark: bool) -> str:
    reds = ["#d9234f", "#f0507a", "#b5173e", "#ff8aa8", "#e83e6c"] if not dark else ["#e0405f", "#ff7896", "#c02a4c", "#ffa3b8", "#f05a7c"]
    p = []
    if dark:
        p.append(stars(64, 161, "#ffe9f0", 250, twinkles=lambda x, y: x < 420 or y < 120))
        p.append(moon(250, 80, 22, "#fbeadf", "#ffd6e2"))
        far, mid, near, near_hi, bark, path_c = "#2e2142", "#2a2a3e", "#24302c", "#2b3832", "#2a1c24", "#3a3240"
        greens, sky, grassc = ["#1f2a2c", "#243230", "#283634"], "#1e1430", ["#355040", "#2c4436", "#3a5a46"]
        crown = ["#6e1a34", "#8a2240", "#b02a4e", "#d84468", "#f07a96"]
    else:
        far, mid, near, near_hi, bark, path_c = "#e6c3d0", "#c5cfae", "#a9be8c", "#b8ca9c", "#5a3c34", "#e8d6c8"
        greens, sky, grassc = ["#8ea07e", "#99ab88", "#a5b693"], "#f6dde4", ["#7fa265", "#6e9257", "#91b274"]
        crown = ["#b5173e", "#c8204a", "#e23c64", "#f7708f", "#ffb0c4"]
    # heart-shaped clouds drifting by
    cloud_c = "#ffe6ee" if not dark else "#3a2440"
    for (x, y, s, drift, dur) in [(-200, 70, 2.2, 36, 70), (110, 50, 2.6, 30, 80), (390, 84, 1.7, -26, 75)]:
        p.append(motion(f'<g opacity="{0.9 if not dark else 0.7}" transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" '
                        f'values="{x} {y};{x + drift} {y};{x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
                        f'<path d="{heart(0, 0, 12 * s)}" fill="{cloud_c}"/></g>'))
    p.append(f'<path d="{ridge(300, 18, 6, 162)}" fill="{big(far)}"/>')
    line = (334, 14, 5, 163)
    p.append(f'<path d="{ridge(*line)}" fill="{big(mid)}"/>')
    p.append(treeline(lambda x: ridge_y(*line, x), X0 - 10, 420, greens, 164, 14, 26, conifer_share=.35,
                      haze=sky, haze_t=.4, hi_t=.2 if not dark else .06))
    # a row of small heart-shaped trees along the far hill
    for x in range(-330, 400, 92):
        y = ridge_y(*line, x) + 4
        p.append(f'<path d="M{x - 1} {y}v-16h2v16z" fill="{bark}"/><path d="{heart(x, y - 24, 9)}" fill="{_blend(crown[2], sky, .35)}"/>')
    p.append(f'<path d="{ridge(384, 10, 5, 165)}" fill="{big(near)}"/>')
    p.append(f'<path d="{ridge(398, 8, 6, 166)}" fill="{near_hi}" opacity="0.6"/>')
    p.append(f'<path d="M280 480C320 446 400 420 520 408L560 408C470 422 400 450 380 480Z" fill="{path_c}" opacity="0.85"/>')
    # the big tree: bare limbs under a crown of hearts
    p.append(tree(600, 412, 190, bark, "#7a5648" if not dark else "#46303a", [bark] * 5, 167, depth=4, spread=.9, trunk=.4, leafless=True))
    p.append(heart_crown(600, 236, 5.4, crown, 168))
    # lamp post, and a garland of hearts from the lamp to the tree
    lx, ly = 440, 414
    pole, lamp = ("#3a3440", "#ffe7a8") if not dark else ("#14121a", "#ffd982")
    pts = [(lx + 6 + (590 - lx - 6) * i / 8, ly - 112 + 30 * 4 * (i / 8) * (1 - i / 8)) for i in range(9)]
    p.append(f'<path d="M{"L".join(f"{_n(x)} {_n(y)}" for x, y in pts)}" stroke="{pole}" stroke-width="1.2" fill="none"/>'
             + "".join(f'<path d="{heart(x, y + 8, 5.5)}" fill="{reds[i % 5]}"/>' for i, (x, y) in enumerate(pts[1:-1])))
    # a Victorian park lamp: stepped plinth, fluted post with collars, scrolled arms, glazed lantern
    pole_hi = _blend(pole, "#ffffff", .25)
    p.append(f'<path d="M{lx - 9} {ly}h18v-4h-2v-5h-14v5h-2zM{lx - 5} {ly - 9}l1 -6h8l1 6z" fill="{pole}"/>'
             f'<path d="M{lx - 3} {ly - 15}L{lx - 2} {ly - 104}h4L{lx + 3} {ly - 15}z" fill="{pole}"/>'
             f'<path d="M{lx - 1} {ly - 16}L{lx - .4} {ly - 102}" stroke="{pole_hi}" stroke-width=".8"/>'
             f'<path d="M{lx - 4} {ly - 40}h8v3h-8zM{lx - 3.6} {ly - 80}h7.2v2.4h-7.2zM{lx - 5} {ly - 106}h10v3h-10z" fill="{pole}"/>'
             f'<path d="M{lx - 2} {ly - 96}c-6 0 -10 -4 -8 -8c1 -2 4 -2 4 0M{lx + 2} {ly - 96}c6 0 10 -4 8 -8c-1 -2 -4 -2 -4 0" stroke="{pole}" stroke-width="1.6" fill="none"/>')
    defs_l = f'<linearGradient id="lampg{"d" if dark else "l"}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d8"/><stop offset="1" stop-color="{lamp}"/></linearGradient>'
    p.append(defs_l + f'<path d="M{lx - 8} {ly - 108}L{lx - 11} {ly - 128}H{lx + 11}L{lx + 8} {ly - 108}Z" fill="url(#lampg{"d" if dark else "l"})"/>'
             f'<path d="M{lx - 8} {ly - 108}L{lx - 11} {ly - 128}H{lx + 11}L{lx + 8} {ly - 108}ZM{lx} {ly - 108}V{ly - 128}" stroke="{pole}" stroke-width="1.6" fill="none" stroke-linejoin="round"/>'
             f'<path d="M{lx - 10} {ly - 107}h20v2h-20zM{lx - 14} {ly - 128}h28l-4 -5h-20zM{lx - 9} {ly - 133}q9 -9 18 0z" fill="{pole}"/>'
             f'<path d="M{lx} {ly - 140}v-4" stroke="{pole}" stroke-width="1.6"/><circle cx="{lx}" cy="{ly - 145}" r="1.8" fill="{pole}"/>'
             f'<path d="{heart(lx, ly - 117, 3.4)}" fill="{reds[0]}"/>')
    if dark:
        p.append(f'<radialGradient id="lampglow"><stop offset="0" stop-color="{lamp}" stop-opacity="0.28"/><stop offset="1" stop-color="{lamp}" stop-opacity="0"/></radialGradient>'
                 f'<circle cx="{lx}" cy="{ly - 118}" r="70" fill="url(#lampglow)"/><ellipse cx="{lx}" cy="{ly + 2}" rx="60" ry="9" fill="url(#lampglow)"/>')
        p.append(lantern_glow(lx, ly - 118, 26, lamp))
    # a park bench under the tree: cast-iron scrolled ends, wooden slats lit along their top edge
    wood, iron = ("#9a6a44", "#2e2a34") if not dark else ("#5e4030", "#14121a")
    wood_hi, wood_lo = _blend(wood, "#ffffff", .25), _blend(wood, "#000000", .3)
    bx, by = 600, 420
    slats_back = [(by - 52, 5), (by - 44, 5), (by - 36, 4.5)]
    slats_seat = [(by - 27, 3.5), (by - 23.5, 3.5)]
    p.append(f'<ellipse cx="{bx + 40}" cy="{by + 2}" rx="58" ry="5" fill="#000" opacity="0.16"/>'
             + "".join(f'<rect x="{bx - 4}" y="{y}" width="88" height="{hh}" rx="1.2" fill="{wood}"/>'
                       f'<path d="M{bx - 3} {y + .6}h86" stroke="{wood_hi}" stroke-width=".9"/><path d="M{bx - 3} {y + hh - .4}h86" stroke="{wood_lo}" stroke-width=".8"/>'
                       for y, hh in slats_back)
             + f'<path d="M{bx - 6} {by - 28}h92l3 4h-98z" fill="{wood_hi}"/>'
             + "".join(f'<path d="M{bx - 9} {y}h98v{hh}h-98z" fill="{wood}"/><path d="M{bx - 9} {y + hh}h98" stroke="{wood_lo}" stroke-width=".8"/>'
                       for y, hh in slats_seat))
    def end(x0: float, flip: int) -> str:
        """One cast-iron end, flip = 1 on the left: back post, splayed legs with feet, a curled armrest."""
        o = -flip
        return (f'<path d="M{x0 - 1.6} {by - 57}h3.2l-.4 37h-2.4z'
                f'M{x0 - 1.6} {by - 22}L{x0 + o * 7} {by - 1}h{-o * 3.4}L{x0 + 1} {by - 20}z'
                f'M{x0 + 1.6} {by - 22}L{x0 - o * 5} {by - 1}h{o * 3}L{x0 - 1} {by - 20}z" fill="{iron}"/>'
                f'<path d="M{x0} {by - 36}C{x0 + o * 6} {by - 38} {x0 + o * 12} {by - 36} {x0 + o * 12} {by - 30}c0 4 {-o * 5} 4 {-o * 4} 0" '
                f'stroke="{iron}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
                f'<path d="M{x0 + o * 12} {by - 30}L{x0 + o * 9} {by - 1}" stroke="{iron}" stroke-width="2" stroke-linecap="round"/>'
                f'<path d="M{x0 + o * 8} {by}h{o * 4}M{x0 - o * 6} {by}h{-o * 3}" stroke="{iron}" stroke-width="2" stroke-linecap="round"/>'
                f'<path d="M{x0} {by - 57}q{-o * 2} -3 {o * 1} -4" stroke="{iron}" stroke-width="2" fill="none" stroke-linecap="round"/>')
    p.append(end(bx + 2, 1) + end(bx + 78, -1) + f'<path d="{heart(bx + 40, by - 42, 4)}" fill="{reds[2]}"/>')
    # heart balloons tied to the bench
    string = "#7a6a70" if not dark else "#a898a8"
    for (x, y, c, s, dl) in [(486, 262, 0, 1.0, 0), (512, 232, 3, .85, 1.2), (462, 238, 4, .8, 2.1), (494, 204, 1, .7, .6)]:
        p.append(motion(f'<g><animateTransform attributeName="transform" type="rotate" values="-3 {bx} {by - 26};3 {bx} {by - 26};-3 {bx} {by - 26}" dur="{f(5 + s)}s" begin="-{dl}s" repeatCount="indefinite"/>'
                        f'<path d="M{x} {f(y + 22 * s)}Q{f(x + 10)} {f((y + by) / 2)} {bx} {by - 26}" stroke="{string}" stroke-width="1" fill="none"/>'
                        f'<path d="{heart(x, y, 20 * s)}" fill="{reds[c]}"/>'
                        f'<ellipse cx="{f(x - 9 * s)}" cy="{f(y - 10 * s)}" rx="{f(4 * s)}" ry="{f(7 * s)}" transform="rotate(30 {f(x - 9 * s)} {f(y - 10 * s)})" fill="#fff" opacity="0.4"/></g>'))
    # grass, and heart petals scattered on it
    p.append(grass(169, 402, 480, 140, grassc))
    r = random.Random(170)
    petals = {c: [] for c in reds[:4]}
    for _ in range(80):
        petals[r.choice(reds[:4])].append(heart(r.uniform(X0, W), r.uniform(412, 476), r.uniform(2.2, 4)))
    p.append("".join(f'<path d="{"".join(d)}" fill="{c}" opacity="0.9"/>' for c, d in petals.items()))
    # hearts rising into the sky
    r = random.Random(171)
    p.append("".join(falling(f'<path d="{heart(0, 0, r.uniform(4, 10))}" fill="{r.choice(reds)}" opacity="0.85"/>', r.uniform(-300, 740), r.uniform(-120, 40),
                             r.uniform(11, 18), r.uniform(0, 18), spin=False, y0=H + 20, y1=-30) for _ in range(26)))
    return svg("".join(p))


# ----------------------------------------------------------------------------- St Patrick's Day
def stpatrick(dark: bool) -> str:
    p = []
    if dark:
        p.append(stars(70, 181, "#ffffff", 250, twinkles=lambda x, y: y < 150))
        p.append(moon(150, 74, 22, "#f2f0dc", "#e8f2dc"))
        hills = ["#173a2c", "#1a4a30", "#1f5634", "#24603a"]
        wall, wall_hi, sky, bow = "#4a5050", "#5c6262", "#0f2422", .16
        greens, grassc = ["#14301f", "#183824", "#1c3f28"], ["#2f6a3a", "#27592f", "#3a7a44"]
        clover, stem = ["#3f9a52", "#2f8044", "#55b066"], "#245a30"
    else:
        p.append(cloud(-220, 54, .8, "#ffffff", .85, 40, 75) + cloud(60, 40, .9, "#ffffff", .9, 30, 70) + cloud(300, 70, .7, "#ffffff", .8, -30, 80))
        hills = ["#a9d5a0", "#7fc274", "#5fae58", "#72bb63"]
        wall, wall_hi, sky, bow = "#9a9a90", "#b8b8ae", "#dcefe6", .6
        greens, grassc = ["#4f8f4a", "#5a9a52", "#66a75c"], ["#3f8f3a", "#2f7a30", "#55a548"]
        clover, stem = ["#2f9a46", "#1f7f38", "#46b05a"], "#2a6e30"
    p.append(f'<path d="{ridge(302, 20, 6, 182)}" fill="{big(hills[0])}"/>')
    # rainbow, ending in the pot of gold on the right
    # a real rainbow is light, not paint: colours melting into each other across one translucent
    # band, fading out where it reaches the ground (a radial gradient, and a mask on the ends)
    cx, cy, rr = 400, 420, 236
    k = "d" if dark else "l"
    bands = [(.78, "#7a5ac8", 0), (.81, "#7a5ac8", .8), (.85, "#3a86d8", 1), (.89, "#4fb85a", 1), (.93, "#f5d33a", 1), (.96, "#f39a2a", 1),
             (.985, "#e8453c", .9), (1, "#e8453c", 0)]
    stops = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in bands)
    ri = rr * .78
    p.append(f'<defs><radialGradient id="bow{k}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{rr}">{stops}</radialGradient>'
             f'<linearGradient id="bowfade{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0.55" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
             f'<mask id="bowmask{k}"><rect x="{cx - rr}" y="{cy - rr}" width="{2 * rr}" height="{rr}" fill="url(#bowfade{k})"/></mask></defs>'
             f'<path d="M{cx - rr} {cy}A{rr} {rr} 0 0 1 {cx + rr} {cy}H{f(cx + ri)}A{f(ri)} {f(ri)} 0 0 0 {f(cx - ri)} {cy}Z" '
             f'fill="url(#bow{k})" opacity="{bow}" mask="url(#bowmask{k})"/>')
    line = (336, 14, 5, 183)
    p.append(f'<path d="{ridge(*line)}" fill="{big(hills[1])}"/>')
    p.append(grove(lambda x: ridge_y(*line, x), X0 - 10, 300, dark, sky, 184,
                   {"green": greens, "lit": _blend(greens[-1], "#ffffff", .3 if not dark else .1), "shade": _blend(greens[0], "#000000", .25),
                    "trunk": "#5a4232" if not dark else "#2a2420", "bloom": [(greens[1], _blend(greens[1], "#ffffff", .3 if not dark else .1))]}))
    # dry-stone walls across the fields
    walls = []
    for y0, seed in ((352, 185), (376, 186)):
        pts = _pts(y0, 6, 6, seed)
        walls.append("M" + " ".join(f"{_n(x)} {_n(y)}" for x, y in pts))
    p.append(f'<path d="{ridge(372, 12, 5, 187)}" fill="{big(hills[2])}"/>')
    p.append(f'<path d="{"".join(walls)}" stroke="{wall}" stroke-width="5" stroke-dasharray="7 2" stroke-linecap="round" fill="none"/>'
             f'<path d="{"".join(walls)}" stroke="{wall_hi}" stroke-width="2" stroke-dasharray="4 5" stroke-linecap="round" fill="none" transform="translate(0 -2)"/>')
    # sheep grazing on the hill
    fleece, face = ("#f4f2ea", "#2a2a2a") if not dark else ("#b8b8b0", "#101010")
    for (x, y, s) in [(-80, 360, .8), (40, 368, 1), (210, 362, .7)]:
        p.append(f'<g transform="translate({x} {y}) scale({s})"><path d="M-8 6v6M6 6v6" stroke="{face}" stroke-width="2"/>'
                 f'<g fill="{fleece}"><circle cx="-6" cy="0" r="7"/><circle cx="2" cy="-2" r="7"/><circle cx="7" cy="2" r="6"/><circle cx="-1" cy="4" r="6"/></g>'
                 f'<ellipse cx="13" cy="1" rx="4" ry="5" fill="{face}"/></g>')
    # whitewashed pub under a thick thatch, its sign showing a pint
    hx, hy = 470, 398
    wall_c, stone_c, thatch, thatch2, frame, door = (("#f7f3ea", "#a8a49a", "#c9973e", "#a8782c", "#2f6e3a", "#b3261e") if not dark
                                                     else ("#b9b4a8", "#5e5a54", "#7a5c2c", "#5e441e", "#1f4a28", "#7e1c16"))
    glass = "#ffd98a" if dark else "#9cc4dc"
    p.append(f'<ellipse cx="{hx}" cy="{hy + 3}" rx="80" ry="7" fill="#000" opacity="0.14"/>'
             # walls, slightly uneven, on a row of field stones
             f'<path d="M{hx - 62} {hy}L{hx - 61} {hy - 44}Q{hx} {hy - 47} {hx + 61} {hy - 44}L{hx + 62} {hy}Z" fill="{wall_c}"/>'
             + "".join(f'<ellipse cx="{hx - 58 + i * 11}" cy="{hy - 3}" rx="5.6" ry="3.4" fill="{stone_c}"/>' for i in range(11))
             # stone chimneys at both gables
             + f'<path d="M{hx - 54} {hy - 84}h14v34h-14zM{hx + 40} {hy - 84}h14v34h-14z" fill="{stone_c}"/>'
             f'<path d="M{hx - 56} {hy - 86}h18v4h-18zM{hx + 38} {hy - 86}h18v4h-18z" fill="{_blend(stone_c, "#000000", .25)}"/>'
             # thick rounded thatch, a ridge cap and straw texture
             f'<path d="M{hx - 72} {hy - 38}Q{hx - 70} {hy - 76} {hx - 40} {hy - 80}H{hx + 40}Q{hx + 70} {hy - 76} {hx + 72} {hy - 38}'
             + "".join(f"Q{hx + 72 - i * 12 - 6} {hy - 33 + (i % 2) * 2} {hx + 72 - (i + 1) * 12} {hy - 38}" for i in range(12)) + f'Z" fill="{thatch}"/>'
             f'<path d="M{hx - 44} {hy - 79}Q{hx} {hy - 86} {hx + 44} {hy - 79}L{hx + 40} {hy - 74}Q{hx} {hy - 80} {hx - 40} {hy - 74}Z" fill="{thatch2}"/>'
             f'<path d="{"".join(f"M{hx - 60 + i * 8} {hy - 42}l{(i % 3) - 1} -24" for i in range(16))}" stroke="{thatch2}" stroke-width="1.1" opacity="0.7"/>'
             # half-door with a brass knob, a lantern beside it
             f'<path d="M{hx - 9} {hy}v-24q9 -6 18 0v24z" fill="{door}"/><path d="M{hx - 9} {hy - 12}h18" stroke="#000" stroke-opacity="0.3" stroke-width="1.4"/>'
             f'<circle cx="{hx + 5}" cy="{hy - 10}" r="1.4" fill="#e8c040"/>'
             f'<path d="M{hx + 13} {hy - 30}h6v9h-6z" fill="#ffd56a" stroke="#2a2a2a" stroke-width="1.2"/>')
    for wx in (hx - 40, hx + 26):
        p.append(f'<rect x="{wx}" y="{hy - 32}" width="16" height="15" fill="{glass}"/>'
                 f'<path d="M{wx} {hy - 32}h16v15h-16zM{wx + 8} {hy - 32}v15M{wx} {hy - 24.5}h16" stroke="{frame}" stroke-width="1.8" fill="none"/>'
                 f'<rect x="{wx - 2}" y="{hy - 17}" width="20" height="4" fill="#7a4a22"/>'
                 + "".join(f'<circle cx="{wx + 1 + i * 3.5}" cy="{hy - 18}" r="2" fill="{c}"/>' for i, c in enumerate(["#e8384a", "#f2557a", "#e8384a", "#ffd23a", "#e8384a", "#f2557a"])))
    if dark:
        p.append(f'<circle cx="{hx}" cy="{hy - 22}" r="70" fill="#ffd98a" opacity="0.09"/>')
    # the pub sign on its bracket, swinging gently around its hook (rotation in the translated frame)
    sx, sy = hx + 62, hy - 44
    p.append(f'<path d="M{sx} {sy}h26M{sx} {sy + 10}l14 -10" stroke="#1d1a1a" stroke-width="2" fill="none"/>')
    p.append(motion(f'<g transform="translate({sx + 18} {sy})"><animateTransform attributeName="transform" type="rotate" values="-4;4;-4" dur="3.5s" repeatCount="indefinite" additive="sum"/>'
                    '<path d="M-6 0v4M6 0v4" stroke="#1d1a1a" stroke-width="1.2"/><rect x="-11" y="4" width="22" height="26" rx="2" fill="#2a4a2e" stroke="#d9a92c" stroke-width="1.6"/>'
                    '<path d="M-4 26L-5 14Q-6 11 -5.5 9H5.5Q6 11 5 14L4 26Z" fill="#1c100a"/><path d="M-5.6 9q0 -3 5.6 -3q5.6 0 5.6 3z" fill="#f6ecd2"/></g>'))
    smoke = "#ffffff" if not dark else "#7a8a84"
    p.append(motion("".join(
        f'<circle cx="{hx + 47}" cy="{hy - 92}" r="5" fill="{smoke}" opacity="0">'
        f'<animate attributeName="cy" values="{hy - 88};{hy - 150}" dur="4.4s" begin="-{f(i * 1.1)}s" repeatCount="indefinite"/>'
        f'<animate attributeName="r" values="4;11" dur="4.4s" begin="-{f(i * 1.1)}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.7;0" dur="4.4s" begin="-{f(i * 1.1)}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cx" values="{hx + 47};{hx + 68}" dur="4.4s" begin="-{f(i * 1.1)}s" repeatCount="indefinite"/></circle>' for i in range(4))))
    p.append(f'<path d="{ridge(404, 8, 6, 188)}" fill="{big(hills[3])}"/>')
    # pot of gold at the rainbow's end
    px, py = cx + rr - 22, 432
    gold, gold2, pot = ("#f5c430", "#d99a12", "#22262a") if not dark else ("#e8b830", "#b88410", "#0c0e10")
    p.append(f'<ellipse cx="{px}" cy="{py + 18}" rx="40" ry="6" fill="#000" opacity="0.18"/>'
             f'<g fill="{gold}"><circle cx="{px - 20}" cy="{py - 18}" r="8"/><circle cx="{px - 6}" cy="{py - 24}" r="9"/><circle cx="{px + 9}" cy="{py - 22}" r="8"/>'
             f'<circle cx="{px + 21}" cy="{py - 16}" r="7"/><circle cx="{px}" cy="{py - 14}" r="10"/></g>'
             f'<path d="M{px - 18} {py - 22}h6M{px - 2} {py - 28}h6M{px + 6} {py - 18}h6" stroke="{gold2}" stroke-width="1.6"/>'
             f'<path d="M{px - 30} {py - 12}C{px - 36} {py + 18} {px - 16} {py + 22} {px} {py + 22}C{px + 16} {py + 22} {px + 36} {py + 18} {px + 30} {py - 12}Z" fill="{pot}"/>'
             f'<rect x="{px - 34}" y="{py - 16}" width="68" height="8" rx="4" fill="{pot}"/>'
             f'<path d="M{px - 22} {py - 4}q-2 14 8 20" stroke="#fff" stroke-opacity="0.18" stroke-width="3" fill="none"/>'
             f'<ellipse cx="{px + 44}" cy="{py + 14}" rx="7" ry="3" fill="{gold}"/><ellipse cx="{px - 46}" cy="{py + 16}" rx="7" ry="3" fill="{gold2}"/>')
    if dark:
        p.append(f'<circle cx="{px}" cy="{py - 18}" r="54" fill="{gold}" opacity="0.10"/>')
    r = random.Random(189)
    p.append(motion("".join(f'<path d="M{f(px + dx)} {f(py + dy - 4)}v8M{f(px + dx - 4)} {f(py + dy)}h8" stroke="#fffbe0" stroke-width="1.6" stroke-linecap="round">'
                            f'{twinkle(r.uniform(1.2, 2.2), r.uniform(0, 2), 0)}</path>' for dx, dy in [(-14, -30), (8, -34), (22, -24), (-2, -20)])))
    # grass and shamrocks in the foreground
    p.append(grass(190, 408, 480, 150, grassc))
    r = random.Random(191)
    p.append("".join(f'<g transform="translate({_n(r.uniform(X0, W))} {_n(r.uniform(420, 474))}) rotate({r.randint(-30, 30)})">{shamrock(r.uniform(5, 9), r.choice(clover), stem)}</g>'
                     for _ in range(40)))
    # the beer corner: a barrel on its trestle, pints of stout and ale on top
    oak, oak2, hoop, metal = ("#9a6334", "#7a4a22", "#3a3633", "#c9c2b4") if not dark else ("#5a3a20", "#442a16", "#141210", "#8a8478")
    stout, ale, foam = "#1c100a", "#e39a26", "#f6ecd2"
    bx, by = 352, 458
    staves = "".join(f"M{bx - 40} {by - 52 + i * 7}Q{bx} {by - 55 + i * 7 + (i - 3) * .8} {bx + 40} {by - 52 + i * 7}" for i in range(1, 6))
    p.append(f'<ellipse cx="{bx}" cy="{by + 1}" rx="54" ry="5" fill="#000" opacity="0.2"/>'
             f'<path d="M{bx - 30} {by}l8 -22h6l-6 22zM{bx + 30} {by}l-8 -22h-6l6 22z" fill="{oak2}"/>'
             f'<path d="M{bx - 40} {by - 54}Q{bx} {by - 62} {bx + 40} {by - 54}Q{bx + 46} {by - 38} {bx + 40} {by - 20}Q{bx} {by - 14} {bx - 40} {by - 20}Q{bx - 46} {by - 38} {bx - 40} {by - 54}Z" fill="{oak}"/>'
             f'<path d="{staves}" stroke="{oak2}" stroke-width="1.2" fill="none"/>'
             f'<path d="M{bx - 26} {by - 58}q-4 20 0 41M{bx + 26} {by - 58}q4 20 0 41" stroke="{hoop}" stroke-width="4" fill="none"/>'
             f'<path d="M{bx - 36} {by - 50}Q{bx} {by - 57} {bx + 34} {by - 50}" stroke="#fff" stroke-opacity="0.18" stroke-width="3" fill="none"/>'
             f'<ellipse cx="{bx + 41}" cy="{by - 37}" rx="5" ry="17" fill="{oak2}"/>'
             f'<path d="M{bx + 44} {by - 34}h10v5h-4v6h-3v-6h-3z" fill="{metal}"/><rect x="{bx + 50}" y="{by - 42}" width="3" height="9" rx="1" fill="#1a1a1a"/>')

    def pint(beer: str, s: float = 1) -> str:
        """A tulip pint glass standing on the origin, foam head and glint."""
        return (f'<g transform="scale({s})"><path d="M-7 0L-8 -16Q-10 -22 -9 -30H9Q10 -22 8 -16L7 0Z" fill="{beer}"/>'
                '<path d="M-9.4 -30q0 -6 9.4 -6q9.4 0 9.4 6q-2 2 -4 0q-2 3 -5 0q-3 3 -5 0q-2 2 -4.8 0z" fill="#f6ecd2"/>'
                '<path d="M-5 -4L-6 -16Q-7 -20 -6.5 -28" stroke="#fff" stroke-opacity="0.45" stroke-width="1.6" fill="none"/></g>')
    p.append(f'<g transform="translate({bx - 18} {by - 57})">{pint(stout, .8)}</g><g transform="translate({bx + 4} {by - 58})">{pint(ale, .8)}</g>'
             f'<g transform="translate({bx + 22} {by - 56}) rotate(80)">{pint(stout, .7)}</g>')
    p.append(f'<path d="M{bx + 30} {by - 52}q8 2 6 10q-2 8 4 14" stroke="{foam}" stroke-width="2.4" fill="none" opacity="0.8"/>'
             f'<g transform="translate({bx + 58} {by})">{pint(ale, .8)}</g><g transform="translate({bx + 70} {by + 1}) rotate(96)">{pint(stout, .7)}</g>')

    # a band of tipsy leprechauns drinking and laughing, swaying on their feet
    gold_c = "#f7c535" if not dark else "#d9a92c"
    skin = "#f6cfa8" if not dark else "#d2a684"

    def lep(x, y, s, coat, beard, pose, tilt, dur, beer):
        """A tipsy leprechaun drawn by people.figure(): a green coat over a white shirt, a black belt
        with a gold buckle, a ginger beard, a tall green hat with a buckled band, a pint in hand."""
        import people as PE  # noqa: PLC0415

        h = 96
        u = h / 100
        coat2 = _blend(coat, "#000000", .3)
        poses = {"toast": ("raise", "hip"), "drink": ((-9, -84), "hip"), "laugh": ("out", "front")}

        def long_beard():
            # a full beard reaching the chest, built from locks of hair: sideburns from the temples, a
            # mass shaded from the lit left cheek, locks of three shades that taper and curl at a ragged
            # hem, fine strands, a moustache whose ends curl up; the mouth stays clear beneath it
            hy_, rx, ry = -85 * u, 7.6 * u, 9.2 * u
            my, mw = hy_ + ry * .6, 2 * u
            b = PE.nightc(beard, dark, .15)
            lo, lo2, hi = _blend(b, "#000000", .32), _blend(b, "#000000", .16), _blend(b, "#ffffff", .22)
            bot = hy_ + ry * 2.2
            o = (f'<path d="M{f(-rx * .98)} {f(hy_ - ry * .25)}C{f(-rx * 1.14)} {f(hy_ + ry * 1.1)} {f(-rx * .9)} {f(bot - ry * .3)} 0 {f(bot)}'
                 f'C{f(rx * .9)} {f(bot - ry * .3)} {f(rx * 1.14)} {f(hy_ + ry * 1.1)} {f(rx * .98)} {f(hy_ - ry * .25)}'
                 f'L{f(rx * .82)} {f(hy_ + ry * .2)}C{f(rx * .6)} {f(hy_ + ry * .55)} {f(mw)} {f(my + 2.4 * u)} 0 {f(my + 2.2 * u)}'
                 f'C{f(-mw)} {f(my + 2.4 * u)} {f(-rx * .6)} {f(hy_ + ry * .55)} {f(-rx * .82)} {f(hy_ + ry * .2)}z" fill="{lo2}"/>')
            # locks: (x at the jaw, x at the tip, tip y, width, shade), back ones first
            locks = ((-6.4, -7.6, 1.85, 2.4, lo), (6.4, 7.8, 1.9, 2.4, lo), (-4.6, -5.8, 2.15, 2.6, b), (4.6, 5.4, 2.2, 2.6, b),
                     (-2.4, -3.2, 2.35, 2.4, lo2), (2.2, 2.8, 2.4, 2.4, b), (0, -.6, 2.5, 2.2, b), (-5.2, -4.4, 1.6, 1.6, hi), (1, 1.8, 2.2, 1.4, hi))
            for jx, tx, ty, w, c in locks:
                top = hy_ + ry * (.25 + abs(jx) * .02) if abs(jx) > 4 else my + 2.6 * u
                tip = hy_ + ry * ty
                curl = 1 if tx >= jx else -1
                o += (f'<path d="M{f((jx - w) * u)} {f(top)}C{f((jx - w * 1.1) * u)} {f((top + tip) / 2)} {f((tx - w * .6) * u)} {f(tip - 3 * u)} {f(tx * u)} {f(tip)}'
                      f'q{f(curl * 1.4 * u)} {f(-.4 * u)} {f(curl * 1.6 * u)} {f(-2 * u)}C{f((tx + w * .7) * u)} {f(tip - 4 * u)} {f((jx + w * 1.1) * u)} {f((top + tip) / 2)} {f((jx + w) * u)} {f(top)}z" fill="{c}"/>')
            o += "".join(f'<path d="M{f(k * 1.3 * u)} {f(my + 3.6 * u)}q{f(k * .45 * u)} {f(5 * u)} {f(k * .8 * u + (k % 2) * .6 * u)} '
                f'{f(10 * u - abs(k) * .5 * u)}" stroke="{lo}" stroke-width="{f(.22 * u)}" fill="none" stroke-linecap="round" opacity=".8"/>' for k in range(-5, 6))
            o += f'<path d="M{f(-rx * .78)} {f(hy_ + ry * .6)}q{f(-.8 * u)} {f(5 * u)} {f(.4 * u)} {f(9 * u)}" stroke="{hi}" stroke-width="{f(.5 * u)}" fill="none" stroke-linecap="round" opacity=".55"/>'
            # moustache: two sweeping halves from under the nose, ends curled upward
            o += "".join(f'<path d="M0 {f(my - .6 * u)}C{f(sg * 1.6 * u)} {f(my - 1.6 * u)} {f(sg * 3.2 * u)} {f(my - .6 * u)} {f(sg * 4.2 * u)} {f(my + .4 * u)}'
                         f'q{f(sg * .9 * u)} {f(.2 * u)} {f(sg * 1.2 * u)} {f(-1.2 * u)}q{f(sg * .2 * u)} {f(1.6 * u)} {f(-sg * 1.4 * u)} {f(2 * u)}'
                         f'C{f(sg * 2.6 * u)} {f(my + 1.6 * u)} {f(sg * 1.2 * u)} {f(my + .6 * u)} 0 {f(my + .5 * u)}z" fill="{b}"/>'
                         f'<path d="M{f(sg * .6 * u)} {f(my - .4 * u)}q{f(sg * 1.6 * u)} {f(-.6 * u)} {f(sg * 3.2 * u)} {f(.4 * u)}" stroke="{hi}" stroke-width="{f(.3 * u)}" fill="none" opacity=".7"/>' for sg in (-1, 1))
            return o

        def held(hr, hl, _u):
            return long_beard() + held_pint(hr, hl)

        def held_pint(hr, hl):
            if pose == "drink":
                return f'<g transform="translate({f(hr[0] + 2)} {f(hr[1] + 4)}) rotate(-130)">{pint(beer, .7)}</g>'
            rot = 14 if pose == "toast" else 30
            return f'<g transform="translate({f(hr[0])} {f(hr[1] + 9)}) rotate({rot})">{pint(beer, .7)}</g>'
        body = PE.figure(0, 0, h, coat, coat2, skin, beard, kind="child", pose=poses[pose], hair_style="short", beard=beard, belt="#1d1a1a", collar="#fbf8ee",
                         shoes="#1d1a1a", smile=pose != "drink", cast=False, hold=held)
        hy = -85 * u
        t = hy - 6 * u
        hat = (f'<g transform="rotate({-12 if tilt > 0 else 10} 0 {f(t)})"><ellipse cx="0" cy="{f(t)}" rx="{f(13 * u)}" ry="{f(2.6 * u)}" fill="{coat2}"/>'
               f'<path d="M{f(-8 * u)} {f(t)}L{f(-8.6 * u)} {f(t - 18 * u)}Q0 {f(t - 19.6 * u)} {f(8.6 * u)} {f(t - 18 * u)}L{f(8 * u)} {f(t)}Q0 {f(t + 1.4 * u)} {f(-8 * u)} {f(t)}Z" fill="{coat}"/>'
               f'<path d="M{f(2 * u)} {f(t - .4 * u)}L{f(2.6 * u)} {f(t - 15.4 * u)}L{f(6.6 * u)} {f(t - 15 * u)}L{f(6 * u)} {f(t)}z" fill="#000" opacity=".15"/>'
               f'<path d="M{f(-6.2 * u)} {f(t - 4 * u)}Q0 {f(t - 2.4 * u)} {f(6.2 * u)} {f(t - 4 * u)}V{f(t - 1.4 * u)}Q0 {f(t + .2 * u)} {f(-6.2 * u)} {f(t - 1.4 * u)}Z" fill="#1d1a1a"/>'
               f'<rect x="{f(-2.2 * u)}" y="{f(t - 4.4 * u)}" width="{f(4.4 * u)}" height="{f(3.6 * u)}" rx=".6" fill="none" stroke="{gold_c}" stroke-width="{f(.8 * u)}"/></g>')
        buckles = "".join(f'<rect x="{f(sg * 4.6 * u - 1.4 * u)}" y="{f(-3 * u)}" width="{f(2.8 * u)}" height="{f(1.8 * u)}" fill="{gold_c}"/>' for sg in (-1, 1))
        laugh = ('' if pose == "drink" else
                 f'<path d="M{f(9 * u)} {f(-100 * u)}l4 -3M{f(10 * u)} {f(-94 * u)}l5 -1M{f(-9 * u)} {f(-100 * u)}l-4 -3M{f(-10 * u)} {f(-94 * u)}l-5 -1" stroke="#fff" stroke-width="1.4" stroke-linecap="round" opacity="0.85"/>')
        sc = s * 118 / 96 * 1.15
        return motion(f'<g transform="translate({x} {y}) scale({f(sc * 1.08)} {f(sc)})"><g transform="rotate({tilt})">'
                      f'<animateTransform attributeName="transform" type="rotate" values="{tilt - 5};{tilt + 5};{tilt - 5}" dur="{dur}s" repeatCount="indefinite"/>'
                      f'<ellipse cx="0" cy="1" rx="18" ry="3.4" fill="#000" opacity="0.22"/>{body}{buckles}{hat}{laugh}</g></g>')

    crew = [("#23a046", "#e0702e"), ("#2f8f5a", "#e8e4dc"), ("#3aa655", "#b8402a"), ("#1f7f40", "#8a5a2a")] if not dark else \
           [("#1d7e3c", "#b45a24"), ("#256e46", "#b8b4ac"), ("#2e8444", "#8e3220"), ("#18602f", "#6a4420")]
    p.append(lep(292, 464, .62, *crew[0], "drink", -6, 3.2, stout)
             + lep(526, 458, .6, *crew[1], "toast", 6, 2.6, ale)
             + lep(566, 462, .62, *crew[2], "toast", -4, 2.9, stout)
             + lep(-120, 464, .62, *crew[3], "laugh", 8, 2.2, ale)
             + lep(150, 468, .58, *crew[0][::-1][::-1], "laugh", -7, 2.4, stout))
    # the lucky four-leaf clover in the foreground, veined and sparkling
    cx4, cy4 = 664, 452
    p.append(f'<g transform="translate({cx4} {cy4})"><circle r="34" fill="#fff6b0" opacity="{0.28 if not dark else 0.1}"/>'
             f'<g stroke="{stem}" stroke-width="2.4">{shamrock(17, stem, stem, 4)}</g>{shamrock(17, clover[0], stem, 4)}'
             + "".join(f'<path d="M0 0L{f(math.cos(math.radians(a - 90)) * 14)} {f(math.sin(math.radians(a - 90)) * 14)}" stroke="#ffffff" stroke-opacity="0.3" stroke-width="1"/>' for a in (45, 135, 225, 315))
             + '<circle r="2.4" fill="#ffffff" opacity="0.5"/></g>')
    r = random.Random(193)
    p.append(motion("".join(f'<path d="M{f(cx4 + dx)} {f(cy4 + dy - 5)}v10M{f(cx4 + dx - 5)} {f(cy4 + dy)}h10" stroke="#fffbe0" stroke-width="1.6" stroke-linecap="round">'
                            f'{twinkle(r.uniform(1.2, 2.2), r.uniform(0, 2), 0)}</path>' for dx, dy in [(-24, -20), (22, -24), (26, 10), (-26, 12)])))
    # shamrocks drifting down
    r = random.Random(192)
    p.append("".join(falling(shamrock(r.uniform(5, 8), r.choice(clover), stem, 4 if i % 5 == 0 else 3), r.uniform(360, 740), r.uniform(-160, -40), r.uniform(10, 16), r.uniform(0, 16))
                     for i in range(14)))
    return svg("".join(p))


# ----------------------------------------------------------------------------- Halloween
def jack(x: float, y: float, s: float, dark: bool, lit: bool) -> str:
    """A carved pumpkin with slanted eyes and jagged teeth; a lit one flickers from inside."""
    pk, pk2 = ("#d9661f", "#a84a14") if not dark else ("#c25a1e", "#8a3a12")
    face_c = "#ffd25a" if lit else "#2a1208"
    face = (f'<path d="M{x - 11} {y - 7}l8 3l-2 5zM{x + 11} {y - 7}l-8 3l2 5zM{x - 2} {y}l2 -4l2 4z'
            f'M{x - 12} {y + 3}q12 6 24 0l-2 8l-3 -4l-3 5l-3 -5l-3 5l-3 -5l-3 4z" fill="{face_c}"/>')
    out = (f'<g transform="translate({x} {y}) scale({s}) translate({-x} {-y})">'
           f'<ellipse cx="{x}" cy="{y + 14}" rx="24" ry="3" fill="#000" opacity="0.25"/>'
           f'<ellipse cx="{x - 10}" cy="{y}" rx="11" ry="15" fill="{pk2}"/><ellipse cx="{x + 10}" cy="{y}" rx="11" ry="15" fill="{pk2}"/>'
           f'<ellipse cx="{x}" cy="{y}" rx="12" ry="16" fill="{pk}"/>'
           f'<path d="M{x} {y - 15}q-1 -8 -7 -10" stroke="#3a4a1e" stroke-width="3" fill="none" stroke-linecap="round"/>{face}</g>')
    if lit:  # the candle flickers: a brighter face fades in and out over the carved one
        out += motion(f'<g transform="translate({x} {y}) scale({s}) translate({-x} {-y})" opacity="0.6">'
                      f'{twinkle(.5 + s * .3, x % 1.3, 0)}{face.replace(face_c, "#fff4b0")}</g>')
    return out


def ghost_shape(eye: str) -> str:
    return ('<path d="M-14 -6a14 14 0 0 1 28 0c0 12 -2 20 4 34c-7 -3 -9 3 -14 -2c-3 7 -8 4 -10 9c-3 -6 -6 -4 -8 -8c-2 -12 -2 -22 0 -33z"/>'
            f'<ellipse cx="-5" cy="-5" rx="3.4" ry="5" fill="{eye}"/><ellipse cx="5" cy="-5" rx="3.4" ry="5" fill="{eye}"/>'
            f'<ellipse cx="0" cy="8" rx="3.6" ry="6" fill="{eye}"/>')


def zombie_hand(x: float, y: float, s: float, skin: str, dirt: str, rot: float) -> str:
    """A rotting hand clawing out of its grave: torn sleeve, bony knuckles, broken nails. It rises,
    sways and its fingers clutch at the air; the front of the dirt mound moves with it so the arm
    keeps coming out of the ground."""
    shade = _blend(skin, "#000000", .35)
    open_f = ("M-3.6 -25l-2.6 -6l-1 -5M-1.2 -27l-0.6 -7l0.4 -6M1.4 -27l1 -7l1.4 -5M3.8 -25l2.6 -5l2 -3")
    shut_f = ("M-3.6 -25l-1.4 -5l2 -3M-1.2 -27l0 -6l2 -2M1.4 -27l1.6 -5l-0.6 -3M3.8 -25l2.4 -3l-1 -3")
    nails_o = "M-7.2 -36l0.2 -1.4M-1.4 -40l0.2 -1.4M3.8 -39l0.6 -1.2M8.4 -33l1 -0.8"
    nails_s = "M-3 -33l0.8 -0.8M0.8 -35l0.9 -0.6M2.4 -37l0 -1M5.4 -33l0 -1"
    blood, clot = "#8a0e14", "#5a060a"
    hand = (f'<path d="M-4.6 2L-4.2 -15Q-6 -20 -5.4 -25.4Q0 -29 5.6 -25.4Q6.4 -20 4.4 -15L4.6 2Z" fill="{skin}"/>'   # forearm and palm
            f'<path d="M3 0L3 -15Q4.8 -20 4.4 -24.6" stroke="{shade}" stroke-width="1.6" fill="none"/>'
            f'<path d="M-5.2 -22l-3.6 -1l-2.6 -4.4" stroke="{skin}" stroke-width="2.4" stroke-linecap="round" fill="none"/>'  # thumb
            f'<path d="M-11.4 -27.4l-0.8 -1" stroke="{clot}" stroke-width="1.3" stroke-linecap="round"/>'
            f'<path d="{open_f}" stroke="{skin}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none">'
            f'<animate attributeName="d" values="{open_f};{shut_f};{open_f}" dur="2.6s" repeatCount="indefinite"/></path>'
            f'<path d="{nails_o}" stroke="{clot}" stroke-width="1.3" stroke-linecap="round">'
            f'<animate attributeName="d" values="{nails_o};{nails_s};{nails_o}" dur="2.6s" repeatCount="indefinite"/></path>'
            # knuckles, wrinkles, veins and rot spots
            f'<path d="M-3.4 -26.4q.4 -.6 .8 0M-1 -27.4q.4 -.6 .8 0M1.6 -27.2q.4 -.6 .8 0M4 -25.8q.4 -.6 .8 0'
            f'M-2.6 -20.6q2.2 1.2 4.4 0M-2 -18.6q1.6 .8 3.2 0M-1.6 -13l1.4 2l-1 2.4l1.2 2M1.8 -21l-.6 3l.8 3" stroke="{shade}" stroke-width=".8" stroke-linecap="round" fill="none"/>'
            f'<circle cx="-2.6" cy="-16" r="1.1" fill="{shade}" opacity=".7"/><circle cx="2.6" cy="-9" r=".8" fill="{shade}" opacity=".7"/>'
            # blood: a gash on the forearm with drips, smears on the palm and the bone
            f'<path d="M-3.8 -12.4q2.6 -1.6 5.6 -.4l-.6 1.4q-1.4 -.6 -2.2 .2l-.2 3.6q-.3 .8 -.6 0l-.2 -3.2q-1 .4 -1.8 -1.6z" fill="{blood}"/>'
            f'<path d="M-3.2 -12.2q2.4 -1.2 4.6 -.4" stroke="{clot}" stroke-width=".7" fill="none"/>'
            f'<path d="M2.2 -25q1.6 .4 2.2 2.6q-1 -.6 -1.4 .4q-.2 -1.8 -.8 -3zM-4.6 -24.4l1 1.6l-.2 2.6l-.5 -2.2z" fill="{blood}" opacity=".85"/>'
            f'<path d="M-0.8 -6.6l2.8 -3.4l0.8 4.4z" fill="#ece4d0"/><path d="M-0.4 -6.4l2.6 -.4l-.6 1.2q-1 -.2 -2 -.8z" fill="{blood}"/>'  # bone through the rotten skin
            f'<path d="M-5.4 -5.6L-5 2H5L5.4 -5.6L3.8 -3.6L2.4 -6.6L0.4 -4L-1.6 -7L-3.2 -3.8Z" fill="#3a3448"/>'  # torn sleeve
            f'<path d="M-5.2 -4.2L-3.2 -2.6M2.4 -5.4l.8 2.4M-1.6 -5.6l.4 2" stroke="#24202e" stroke-width=".7"/>'
            f'<path d="M-1.6 -7l.4 2.6l.6 -2zM3.8 -3.6l.3 2.4l.6 -2.4z" fill="{blood}"/>')
    lip = f'<path d="M-15 1q3 -4 7 -2q3 -3 7 -1q4 -3 8 0q4 -1 8 2v4h-30z" fill="{dirt}"/><circle cx="-9" cy="-1" r="1.4" fill="{dirt}"/><circle cx="10" cy="0" r="1.1" fill="{dirt}"/>'
    return (f'<ellipse cx="{x}" cy="{y + 1}" rx="{f(14 * s)}" ry="{f(4 * s)}" fill="{dirt}"/>'
            + motion(f'<g transform="translate({x} {y}) scale({s})"><g><animateTransform attributeName="transform" type="translate" '
                     f'values="0 0;0 -3;0 0" dur="3.4s" repeatCount="indefinite"/><g transform="rotate({rot})"><animateTransform attributeName="transform" '
                     f'type="rotate" values="{rot - 7};{rot + 7};{rot - 7}" dur="2.2s" repeatCount="indefinite"/>{hand}</g></g>{lip}</g>'))


def witch() -> str:
    """A green-faced witch on her broom, flying left with her black cat; her cape, its lining and her
    hair flap in the wind (one `d` morph each)."""
    def flap(up: str, down: str, attrs: str) -> str:
        return f'<path d="{up}" {attrs}><animate attributeName="d" values="{up};{down};{up}" dur="1.2s" repeatCount="indefinite"/></path>'

    return "".join([
        # broom: a knotty ash handle, a bundle of birch twigs bound twice with cord, splaying at the tip
        '<path d="M-30 -1.2Q-8 -3 26 -4.6L26 -1.8Q-8 -.6 -30 1.2Z" fill="#5a3418"/>',
        '<path d="M-29 -.6Q-6 -2.4 24 -4M-20 .2q6 -.6 10 -.6M2 -1.2q5 -.4 9 -.6" stroke="#8a5a2e" stroke-width=".5" fill="none"/>',
        '<ellipse cx="-14" cy="-.6" rx="1.2" ry=".8" fill="#3e2210"/><ellipse cx="8" cy="-1.8" rx="1" ry=".7" fill="#3e2210"/>',
        '<path d="M-30 -1.2q-1.2 1.2 0 2.4" stroke="#3e2210" stroke-width=".8" fill="none"/>',
        '<path d="M24 -6.4L44 -14L47 -9L50 -4L47 1L44 6L24 .6Z" fill="#b8843e"/>',
        '<path d="M26 -5L45 -13M26 -4L48 -9.6M26 -3L50 -5.6M26 -2L49.6 -2.2M26 -1L48.6 1.4M26 0L46 4.6M27 -4.6L39 -9M27 -.4L40 2.4" stroke="#d8a84e" stroke-width=".7"/>',
        '<path d="M26 -4.4L42 -10.6M26 -2.6L45 -5M26 -.6L44 1.8M28 -3.4L36 -4.6" stroke="#7a5424" stroke-width=".6"/>',
        '<path d="M45 -13l3 -1.6M48 -9.6l3 -.4M50 -5.6l2.6 .4M49.6 -2.2l2.4 1.4M48.6 1.4l2 2M46 4.6l1.4 2.6" stroke="#9a6a2e" stroke-width=".5"/>',
        '<path d="M22.6 -7.4h3.6v9h-3.6zM30.4 -8.6h2.4v10.4h-2.4z" fill="#6e4422"/>',
        '<path d="M22.6 -5.4h3.6M22.6 -3.4h3.6M22.6 -1.4h3.6M30.4 -6.4h2.4M30.4 -4h2.4M30.4 -1.6h2.4" stroke="#3e2210" stroke-width=".5"/>',
        # cape and its red lining, behind her
        flap("M2 -18C12 -21 20 -28 31 -27C25 -20 17 -13 6 -12Z", "M2 -18C12 -16 20 -15 31 -11C24 -8 15 -8 6 -12Z", 'fill="#3a1258"'),
        flap("M4 -17C12 -19 18 -24 27 -25C22 -20 15 -15 7 -13Z", "M4 -17C12 -15 18 -14 27 -11C21 -10 14 -10 7 -13Z", 'fill="#a0202a" opacity="0.85"'),
        # striped stocking, curled boot with a buckle
        '<path d="M-2 -3L-9 2L-7.5 4L0 -0.5Z" fill="#f2eee6"/><path d="M-3.6 -2L-1.8 0.6M-6 -0.4L-4.3 2.2" stroke="#2a1040" stroke-width="1.4"/>',
        '<path d="M-9 2L-15 2.5Q-18 2 -18 4.5L-17 6.2L-8 6L-7.5 4Z" fill="#1a1218"/><path d="M-18 4.5q-2 -1 -1 -3" stroke="#1a1218" stroke-width="1.2" fill="none"/>',
        # dress with folds and a ragged hem, belt
        '<path d="M-4 -16C-7 -8 -5 -3 -2 -2L1 -3.5L3 -1.5L6 -3.2L8 -1.6L10 -3L12 -2C10 -7 8 -12 5 -16Z" fill="#6a2a9a"/>',
        '<path d="M1 -14C0 -9 1 -6 2 -3M5 -13C5 -9 6 -6 8 -3" stroke="#4a1a72" stroke-width="0.9" fill="none"/>',
        '<path d="M-3.6 -15.5C-5 -10 -4.5 -6 -3 -3" stroke="#8a4ac0" stroke-width="0.8" fill="none"/>',
        '<path d="M-4.5 -12.5L6.5 -12.3L6.8 -10.6L-4.8 -10.8Z" fill="#1a1218"/>',
        '<path d="M-12.5 2.6h2.4v2h-2.4zM0.2 -12.6h2.4v2.2h-2.4zM-1.3 -28.9h2.6v2.6h-2.6z" fill="none" stroke="#e0bc4a" stroke-width="0.6"/>',  # buckles
        # arm, green hand on the broom
        '<path d="M-1 -14L-13 -5L-11 -3L1 -10Z" fill="#5a2088"/>',
        # streaming red hair
        flap("M2 -24C9 -25 13 -22 19 -25C15 -18 9 -18 3 -18Z", "M2 -24C9 -23 13 -19 19 -18C14 -15 9 -16 3 -18Z", 'fill="#e0702e"'),
        flap("M4 -22C9 -22 12 -21 16 -23M4 -20C8 -20 11 -19 14 -20", "M4 -22C9 -21 12 -19 16 -18.5M4 -20C8 -19 11 -18 14 -17.5",
             'stroke="#a84a18" stroke-width="0.6" fill="none"'),
        # face in profile: high forehead, a long hooked nose with a hairy wart, a jutting chin, a sunken
        # cheek in shade, an ear; a yellow eye under a bushy frown, crow's feet, a crooked grin with one tooth
        '<path d="M-14.5 -5.2a2.3 2.3 0 1 0 4 1.8l-1 -2.2Z" fill="#8ab860"/>',
        '<path d="M-.6 -26.2C-3 -26 -4.4 -24.8 -4.6 -23.4L-5.2 -22.4C-7.6 -21.6 -10 -20.6 -11.4 -19.2C-11.6 -18.4 -10.6 -18.2 -9.4 -18.6'
        'L-6 -18.4L-5.6 -17.6L-5.8 -16.8C-7 -16.2 -7.8 -15.2 -7.2 -14.4C-5.6 -14.2 -3.6 -14.8 -2 -15.8C.6 -15.6 3 -16.6 4.2 -18.6'
        'C5.4 -21.4 4.6 -24.6 2.4 -25.8C1.6 -26.2 .4 -26.3 -.6 -26.2Z" fill="#8ab860"/>',
        '<path d="M-3.4 -18.2C-2.6 -16.6 -1.8 -16 -.6 -15.8C1.6 -15.8 3.4 -16.8 4.2 -18.6C5.4 -21.4 4.6 -24.6 2.4 -25.8C3.4 -23.6 3.2 -20.6 1.6 -19C.4 -17.8 -1.4 -17.6 -3.4 -18.2Z" fill="#6a9846"/>',
        '<path d="M-10.8 -19.4C-9.6 -20.6 -7.4 -21.6 -5.4 -22" stroke="#a8d080" stroke-width=".5" fill="none" stroke-linecap="round"/>',  # light on the nose
        '<path d="M1.6 -22.4c1.2 -.4 2 .4 1.8 1.6c-.2 1 -1.2 1.4 -1.8 .8z" fill="#7aa850"/><path d="M2.2 -21.6q.6 0 .6 .6" stroke="#5a8036" stroke-width=".4" fill="none"/>',  # ear
        '<circle cx="-8.4" cy="-19.8" r=".75" fill="#5a8036"/><path d="M-8.4 -20.5l-.2 -.9M-8 -20.4l.3 -.8" stroke="#2a1a10" stroke-width=".25"/>',  # wart and its hairs
        '<path d="M-3.6 -22.6q1.2 -.9 2.6 -.1q-1.2 .9 -2.6 .1z" fill="#fff6c8"/><circle cx="-2.6" cy="-22.6" r=".55" fill="#d8b018"/><path d="M-2.6 -23v.8" stroke="#1a1218" stroke-width=".3"/>',
        '<path d="M-4.2 -23.6l1.2 -.9l1.4 .1l1 .6" stroke="#3a2a20" stroke-width=".9" fill="none" stroke-linecap="round"/>',  # bushy brow
        '<path d="M-3.8 -23.4l-.5 -.7M-3 -23.9l-.3 -.7M-2.2 -24.1l-.1 -.7" stroke="#3a2a20" stroke-width=".35"/>',
        '<path d="M-.6 -22.4l.8 -.3M-.6 -21.8l.9 .1M-.8 -21.3l.7 .4" stroke="#5a8036" stroke-width=".3"/>',  # crow's feet
        '<path d="M-5.6 -20.2q.8 1.4 .4 2.4" stroke="#5a8036" stroke-width=".35" fill="none"/>',  # nose-to-mouth line
        '<path d="M-5.6 -17.2q1.4 .8 3 -.2q.4 -.4 .8 -.2" stroke="#3a1a10" stroke-width=".5" fill="none" stroke-linecap="round"/>',
        '<path d="M-4.4 -17l.4 .9l.4 -.9z" fill="#f2ecd0"/>',  # crooked tooth
        # hat: crooked cone with a patch, lit brim edge, purple band
        '<path d="M-12 -24Q0 -29 12 -26Q0 -23 -12 -24ZM-5 -25L-1 -40Q5 -47 12 -45Q5 -42 3 -38L5 -25Z" fill="#1e1626"/>',
        '<path d="M-10 -24.6Q0 -27.8 10 -26.2M-3.5 -27L-0.4 -38.5" stroke="#3e3250" stroke-width="0.7" fill="none"/>',
        '<path d="M0.5 -34l2.5 -0.4l0.3 2.4l-2.5 0.4z" fill="#3a2a4a"/>',
        '<path d="M-4.6 -26.6L4.8 -26.4L4.6 -28.6L-4.1 -28.8Z" fill="#8a3ac8"/>',
        '<path d="M-1.3 -28.9h2.6v2.6h-2.6z" fill="none" stroke="#e0bc4a" stroke-width="0.6"/>',
        # black cat riding behind her: arched back lit by the moon, pricked ears, paws on the handle,
        # a curling tail, a green-gold slit-pupil stare and white whiskers
        '<path d="M22 -4C26 -5 29 -9 27 -13C26.4 -15 27.6 -17 29.4 -16.6C30.4 -16.4 30.4 -15.4 29.6 -15.2C28.6 -15 28.4 -13.4 29 -12C30.6 -8 27 -3.4 22 -2.6Z" fill="#141018"/>',
        '<path d="M12.6 -3.6C12 -8 13.4 -11.4 16.6 -12.4C19.6 -13 22.4 -11 22.8 -7.4C23 -5.6 22.6 -4.2 22 -3.4Z" fill="#141018"/>',
        '<path d="M13.6 -4.4h2.6l.4 1.4h-3.2zM18.6 -4.4h2.6l.4 1.4h-3.2z" fill="#141018"/>',  # paws on the handle
        '<path d="M14.4 -13.8a3.6 3.4 0 1 0 7.2 0a3.6 3.4 0 1 0 -7.2 0Z" fill="#141018"/>',
        '<path d="M14.8 -15.2L15 -19.8L17.6 -16.8ZM18.4 -16.8L21 -19.8L21.2 -15.2Z" fill="#141018"/>',
        '<path d="M15.5 -16.2L15.6 -18.4L16.8 -16.9ZM19.2 -16.9L20.4 -18.4L20.5 -16.2Z" fill="#b05a7a"/>',
        '<path d="M16.4 -12.2Q20 -14 22.6 -10.4M22.6 -7.4Q24 -5.6 22 -3.4M27 -13C26.4 -15 27.6 -17 29.4 -16.6" stroke="#5a4a7a" stroke-width=".5" fill="none" opacity="0.8"/>',  # moon rim light
        '<ellipse cx="17.1" cy="-14.4" rx="1" ry=".8" fill="#d8f040"/><ellipse cx="19.1" cy="-14.4" rx="1" ry=".8" fill="#d8f040"/>',
        '<path d="M17.1 -15v1.2M19.1 -15v1.2" stroke="#141018" stroke-width=".35"/><circle cx="17.4" cy="-14.7" r=".2" fill="#fff"/><circle cx="19.4" cy="-14.7" r=".2" fill="#fff"/>',
        '<path d="M18.1 -12.8l-.4 .5h.8z" fill="#b05a7a"/>',
        '<path d="M17.4 -12.4l-3.6 -.6M17.4 -12.2l-3.4 .6M18.8 -12.4l3.6 -.6M18.8 -12.2l3.4 .6" stroke="#e8e8f0" stroke-width=".2" opacity="0.8"/>',
    ])


def halloween(dark: bool) -> str:
    k = "d" if dark else "l"
    defs, p = [], []
    if dark:
        p.append(stars(46, 201, "#fff2e0", 220, twinkles=lambda x, y: x < 380))
        # the moon in a soft halo (a gradient, not stacked discs)
        defs.append(rad("mglow" + k, [(0, "#ffb07a", .32), (.42, "#ff8a4a", .14), (1, "#ff8a4a", 0)]))
        p.append(f'<circle cx="480" cy="165" r="170" fill="url(#mglow{k})"/>'
                 f'<circle cx="480" cy="165" r="62" fill="{big("#f1dfb2")}"/>'
                 '<circle cx="461" cy="153" r="11" fill="#000" opacity="0.05"/><circle cx="502" cy="184" r="7" fill="#000" opacity="0.05"/>')
        far, mid, hill, ground, edge = "#24162e", "#1a1024", "#0c0812", "#120c1a", "#20142c"
        house, roof, win, bark, stone, stone_hi = "#07040b", "#050308", "#ff7a2a", "#07040b", "#3e3a48", "#524c5e"
        fog, sil, skin, dirt, web = "#b8a8d0", "#050308", "#7a8a6a", "#1a1020", "#9a92a8"
    else:
        # a setting sun melting into the dusk: gradients only, no hard-edged disc
        defs.append(rad("dusk" + k, [(0, "#ffb86a", .9), (.35, "#e8502a", .6), (1, "#8a1a2a", 0)]))
        defs.append(rad("sun" + k, [(0, "#fff2c8", 1), (.72, "#ffc878", 1), (.86, "#ffb060", .55), (1, "#ffb060", 0)]))
        p.append(f'<circle cx="480" cy="250" r="230" fill="url(#dusk{k})"/><circle cx="480" cy="250" r="60" fill="url(#sun{k})"/>')
        big("#ffc878")
        far, mid, hill, ground, edge = "#6a3a5c", "#4a2444", "#1c0f20", "#24142a", "#341f3a"
        house, roof, win, bark, stone, stone_hi = "#140a18", "#0e0612", "#ff8a2a", "#140a18", "#6a6274", "#847c8e"
        fog, sil, skin, dirt, web = "#e8d8e8", "#140a18", "#8a9a76", "#2a1830", "#d8d0e0"
    # long wisps of cloud trailing across the moon: stretched, ragged streaks fading out at both
    # ends, their upper edges silvered by the moonlight
    body_c, rim_c = ("#2a1e36", "#c8b8a0") if dark else ("#6a2a3e", "#ffd0a0")
    for i, (x, y, w, h, op, dur) in enumerate([(520, 146, 210, 16, .75, 52), (430, 186, 170, 12, .6, 64), (600, 124, 120, 8, .5, 44)]):
        g = f"wisp{k}{i}"
        r = random.Random(210 + i)
        top = "".join(f"Q{f(-w / 2 + w * (j + .5) / 8)} {f(-h * r.uniform(.5, 1.1))} {f(-w / 2 + w * (j + 1) / 8)} {f(-h * r.uniform(.15, .45))}" for j in range(8))
        bot = "".join(f"Q{f(w / 2 - w * (j + .5) / 6)} {f(h * r.uniform(.2, .5))} {f(w / 2 - w * (j + 1) / 6)} {f(h * r.uniform(0, .2))}" for j in range(6))
        p.append(motion(f'<g transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" values="{x} {y};{x - 120} {y};{x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
                        f'<linearGradient id="{g}"><stop offset="0" stop-color="{body_c}" stop-opacity="0"/><stop offset="0.3" stop-color="{body_c}" stop-opacity="{op}"/>'
                        f'<stop offset="0.7" stop-color="{body_c}" stop-opacity="{op}"/><stop offset="1" stop-color="{body_c}" stop-opacity="0"/></linearGradient>'
                        f'<linearGradient id="{g}r"><stop offset="0" stop-color="{rim_c}" stop-opacity="0"/><stop offset="0.5" stop-color="{rim_c}" stop-opacity="0.5"/>'
                        f'<stop offset="1" stop-color="{rim_c}" stop-opacity="0"/></linearGradient>'
                        f'<path d="M{f(-w / 2)} 0{top}{bot}Z" fill="url(#{g})"/>'
                        f'<path d="M{f(-w / 2)} 0{top}" stroke="url(#{g}r)" stroke-width="1.2" fill="none"/></g>'))
    p.append(f'<path d="{ridge(306, 18, 6, 202)}" fill="{big(far)}"/>')
    # a dead forest on the far hill
    p.append(f'<path d="{"".join(f"M{x} {_n(ridge_y(342, 14, 5, 203, x) + 4)}l2 -{h}l1 6l4 -8l-3 10l2 {h - 8}z" for x, h in [(x, 20 + (x * 7) % 18) for x in range(X0, 720, 23)])}" fill="{mid}"/>')
    p.append(f'<path d="{ridge(342, 14, 5, 203)}" fill="{big(mid)}"/>')
    # haunted house on its hill, broken shutters and a glowing attic
    p.append(f'<path d="M300 480C380 400 470 338 556 332H720V480Z" fill="{big(hill)}"/>')
    hb = 334
    trim = "#22162c" if dark else "#2e1c36"

    def arch(x: float, y: float, w: float, h: float) -> str:
        return f"M{x} {y + h}v{-(h - w / 2)}a{w / 2} {w / 2} 0 0 1 {w} 0v{h - w / 2}z"

    # chimney, crooked, with broken bricks
    p.append(f'<path d="M662 {hb - 78}l1 -34h11l-1 34zM661 {hb - 114}h14v4h-14zM664 {hb - 118}h3v4h-3zM670 {hb - 116}h3v2h-3z" fill="{roof}"/>')
    # tower: tall body, witch-hat roof with a finial and a bent weathervane
    p.append(f'<path d="M560 {hb}V{hb - 104}H598V{hb}Z" fill="{house}"/>'
             f'<path d="M552 {hb - 100}Q570 {hb - 112} 575 {hb - 150}L579 {hb - 176}L583 {hb - 150}Q588 {hb - 112} 606 {hb - 100}Z" fill="{roof}"/>'
             f'<path d="M579 {hb - 176}v-12M579 {hb - 184}l-7 -2M574 {hb - 188}l-2 2l2 2" stroke="{roof}" stroke-width="1.6" fill="none"/>'
             f'<circle cx="579" cy="{hb - 177}" r="2.2" fill="{roof}"/>')
    # main body, sagging gable roof
    p.append(f'<path d="M590 {hb}V{hb - 68}H686V{hb}Z" fill="{house}"/>'
             f'<path d="M580 {hb - 64}L628 {hb - 114}L638 {hb - 106}L645 {hb - 110}L696 {hb - 64}Z" fill="{roof}"/>')
    # clapboard siding, shingle rows on the roofs, corner trims and a cornice
    sid = "".join(f"M592 {y}h92" for y in range(hb - 60, hb, 5)) + "".join(f"M562 {y}h34" for y in range(hb - 98, hb, 5))
    sh = "".join(f"M{f(579 - (k * 9) * .48)} {hb - 150 + k * 9}" + "q2 2 4 0" * max(1, round((k * 9) * .96 / 4)) for k in range(1, 6))
    sh += "".join(f"M{f(628 - (k * 9) * .96)} {hb - 104 + k * 9}" + "q2.5 2 5 0" * max(1, round((k * 9) * 2.3 / 5)) for k in range(1, 5))
    p.append(f'<path d="{sid}" stroke="{trim}" stroke-width="0.8"/>'
             f'<path d="{sh}" stroke="{trim}" stroke-width="0.8" fill="none"/>'
             f'<path d="M591 {hb}V{hb - 67}M685 {hb}V{hb - 67}M561 {hb}V{hb - 103}M597 {hb - 70}V{hb - 103}M588 {hb - 68}h100M558 {hb - 104}h42" stroke="{trim}" stroke-width="1.6"/>')
    # windows: arched, lit from inside with a soft glow, one boarded up, broken shutters
    defs.append(rad("wglow" + k, [(0, win, .3 if dark else .18), (1, win, 0)]))
    windows = [(570, hb - 92, 14, 20, True), (570, hb - 54, 14, 20, True), (600, hb - 60, 14, 20, True),
               (662, hb - 60, 14, 20, False), (596, hb - 26, 12, 18, dark), (672, hb - 26, 11, 18, True)]
    for (x, y, w, h, lit) in windows:
        if lit:
            p.append(f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{w}" ry="{h * .8}" fill="url(#wglow{k})"/>')
        p.append(f'<path d="{arch(x, y, w, h)}" fill="{win if lit else "#2a1424"}"/>'
                 f'<path d="M{x + w / 2} {y}v{h}M{x} {y + h * .55}h{w}" stroke="{house}" stroke-width="1.4"/>'
                 f'<path d="M{x - 1.5} {y + h}h{w + 3}" stroke="{trim}" stroke-width="1.6"/>')
    p.append(f'<path d="M659 {hb - 52}l20 -4l.5 2.6l-20 4zM660 {hb - 46}l19 3l-.5 2.6l-19 -3z" fill="{trim}"/>'  # boarded window
             f'<path d="M566 {hb - 90}l-4 1v19l4 -1zM585 {hb - 52}l6 3l-2 18l-5 -2zM597 {hb - 58}l-5 2l2 17l4 -1z" fill="{house}"/>')
    p.append(f'<path d="M609 {hb - 46}a3 4 0 1 1 6 0v8h-6z" fill="{house}"/>')  # a figure watching at the window
    # round attic window in the gable
    p.append(f'<ellipse cx="634" cy="{hb - 84}" rx="10" ry="9" fill="url(#wglow{k})"/><circle cx="634" cy="{hb - 84}" r="6" fill="{win}"/>'
             f'<path d="M628 {hb - 84}h12M634 {hb - 90}v12" stroke="{house}" stroke-width="1.2"/><circle cx="634" cy="{hb - 84}" r="6.6" stroke="{trim}" stroke-width="1.4" fill="none"/>')
    # porch: sagging roof on two posts, steps, the door left ajar on a lit hall
    p.append(f'<path d="M614 {hb - 34}L666 {hb - 32}L670 {hb - 26}L610 {hb - 27}Z" fill="{roof}"/>'
             f'<path d="M617 {hb - 27}V{hb - 4}M662 {hb - 26}V{hb - 4}M615 {hb - 20}h4M660 {hb - 20}h4" stroke="{trim}" stroke-width="2"/>'
             f'<ellipse cx="639" cy="{hb - 12}" rx="14" ry="12" fill="url(#wglow{k})"/>'
             f'<path d="{arch(631, hb - 26, 16, 22)}" fill="{win}"/><path d="M631 {hb - 4}V{hb - 18}l7 -3v20z" fill="{roof}"/>'
             f'<path d="M626 {hb - 4}h26v2h-26zM623 {hb - 2}h32v2h-32z" fill="{trim}"/>')
    lit_windows = [(x, y, w, h) for (x, y, w, h, lit) in windows if lit] + [(628, hb - 90, 12, 12)]
    p.append(motion("".join(f'<path d="{arch(x, y, w, h)}" fill="#ff3a1a" opacity="0">'
                            f'<animate attributeName="opacity" values="0;0;0.6;0;0.45;0" keyTimes="0;0.55;0.6;0.66;0.72;1" dur="{3 + i * 1.3}s" repeatCount="indefinite"/></path>'
                            for i, (x, y, w, h) in enumerate(lit_windows))))
    # iron fence, crooked
    pickets = "".join(f"M{x} {hb + 10}l{(x % 3) - 1} -20l2 -5l2 5l{1 - (x % 3)} 20" for x in range(548, 722, 9))
    p.append(f'<path d="{pickets}" fill="{sil}"/><path d="M546 {hb + 2}L720 {hb}M546 {hb - 6}L720 {hb - 9}" stroke="{sil}" stroke-width="2"/>')
    # twisted dead tree, a cobweb stretched across its main fork (behind the limbs) and spiders
    # dangling from its outer twigs
    tips: list[tuple[float, float]] = []
    limbs: list[tuple[int, float, float, float, float]] = []
    crown = tree(430, 414, 250, bark, bark, [bark] * 5, 204, depth=6, spread=1.2, trunk=.28, leafless=True, hang=tips, limbs_out=limbs)
    top = max(d for d, *_ in limbs)

    def side(pick) -> list[tuple[float, float]]:
        """Fork -> outer limb -> its outer child: the edge of the V the web hangs from."""
        pts = [next((x2, y2) for d, _x, _y, x2, y2 in limbs if d == top)]
        for d in (top - 1, top - 2):
            x2, y2 = pick([(lx2, ly2) for dd, lx, ly, lx2, ly2 in limbs if dd == d and (lx, ly) == pts[-1]], key=lambda q: q[0])
            pts.append((x2, y2))
        return pts

    def along(pts: list[tuple[float, float]], t: float) -> tuple[float, float]:
        seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        rest = t * sum(seg)
        for i, sl in enumerate(seg):
            if rest <= sl or i == len(seg) - 1:
                k = rest / sl
                return pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k
            rest -= sl
        return pts[-1]

    left, right = side(min), side(max)
    lt, rt = along(left, .95), along(right, .95)
    anchors = [along(left, t) for t in (.3, .55, .78, .95)]
    anchors += [(lt[0] + (rt[0] - lt[0]) * t, lt[1] + (rt[1] - lt[1]) * t) for t in (.33, .67)]
    anchors += [along(right, t) for t in (.95, .78, .55, .3)]
    hx = sum(x for x, _ in anchors) / len(anchors)
    hy = sum(y for _, y in anchors) / len(anchors) + 6
    spokes = "".join(f"M{f(hx)} {f(hy)}L{f(ax)} {f(ay)}" for ax, ay in anchors)
    spokes += f"M{f(lt[0])} {f(lt[1])}L{f(rt[0])} {f(rt[1])}"
    rings = "".join("M" + "L".join(f"{f(hx + (ax - hx) * t)} {f(hy + (ay - hy) * t)}" for ax, ay in anchors) for t in (.2, .38, .56, .74, .9))
    p.append(f'<path d="{spokes}{rings}" stroke="{web}" stroke-width="0.7" fill="none" opacity="0.75"/>')
    p.append(crown)
    # spiders from the lowest twigs, kept apart and off the dark trunk (they would vanish on it)
    hangers: list[tuple[float, float]] = []
    for x, y in sorted(tips, key=lambda t: -t[1]):
        if abs(x - 430) > 30 and all(abs(x - hx) > 40 for hx, _ in hangers):
            hangers.append((x, y))
        if len(hangers) == 4:
            break
    for i, (x, y) in enumerate(hangers):
        drop, dur = 26 + i * 9, 3 + i * .7
        x, y, low = _n(x), _n(y), _n(y + drop)
        threads = f"M{x} {y}v{drop};M{x} {y}v{drop + 14};M{x} {y}v{drop}"
        p.append(motion(f'<g><path d="M{x} {y}v{drop}" stroke="{web}" stroke-width="0.7"><animate attributeName="d" values="{threads}" dur="{f(dur)}s" repeatCount="indefinite"/></path>'
                        f'<g transform="translate({x} {low})"><animateTransform attributeName="transform" type="translate" '
                        f'values="{x} {low};{x} {int(low) + 14};{x} {low}" dur="{f(dur)}s" repeatCount="indefinite"/>'
                        f'<path d="M-6 -3l3 2l-3 3M-7 1l4 0M6 -3l-3 2l3 3M7 1l-4 0M-5 5l2 -2M5 5l-2 -2" stroke="{sil}" stroke-width="1.1" fill="none"/>'
                        f'<ellipse cx="0" cy="1" rx="3.4" ry="4.2" fill="{sil}"/><circle cx="0" cy="-3.4" r="2" fill="{sil}"/>'
                        '<circle cx="-0.8" cy="-3.8" r="0.6" fill="#ff3a1a"/><circle cx="0.8" cy="-3.8" r="0.6" fill="#ff3a1a"/></g></g>'))
    # graveyard ground, cracked tombstones and hands rising from the graves
    p.append(f'<path d="M{X0} 410C-200 402 -80 418 40 410C200 398 360 420 520 410C620 404 680 414 720 408V480H{X0}Z" fill="{big(ground)}"/>')
    p.append(f'<path d="M{X0} 418C-200 410 -80 426 40 418C200 406 360 428 520 418C620 412 680 422 720 416" stroke="{edge}" stroke-width="3" fill="none"/>')
    stones = []
    for (x, y, w, h, rot, kind) in [(150, 446, 22, 30, -9, "round"), (196, 440, 18, 26, 6, "cross"), (250, 452, 24, 32, 4, "round"),
                                    (-60, 444, 20, 28, -7, "round"), (-150, 452, 18, 26, 12, "cross"), (60, 456, 22, 26, -4, "round"),
                                    (-280, 448, 22, 28, 8, "round")]:
        if kind == "round":
            shape = (f'<path d="M{x - w / 2} {y}v{-h + w / 2}a{w / 2} {w / 2} 0 0 1 {w} 0v{h - w / 2}z" fill="{stone}"/>'
                     f'<path d="M{x + 2} {y - h + 2}l-4 7l5 4l-3 8" stroke="#000" stroke-opacity="0.45" stroke-width="1.2" fill="none"/>'
                     f'<path d="M{x - w / 4} {y - h + w / 2 + 10}h{w / 2}" stroke="#000" stroke-opacity="0.3" stroke-width="1.6"/>')
        else:
            shape = f'<path d="M{x - 3} {y}v{-h}h6v{h}zM{x - w / 2} {y - h + 7}h{w}v6h{-w}z" fill="{stone}"/>'
        shape += f'<path d="M{x - w / 2 + 2} {y}v{-h * .6}" stroke="{stone_hi}" stroke-width="2" opacity="0.6"/>'
        stones.append(f'<g transform="rotate({rot} {x} {y})">{shape}</g><ellipse cx="{x}" cy="{y + 1}" rx="{w * .7}" ry="2.5" fill="#000" opacity="0.25"/>')
    p.append("".join(stones))
    p.append(zombie_hand(118, 462, 1, skin, dirt, -8) + zombie_hand(286, 466, .9, skin, dirt, 10) + zombie_hand(-110, 466, .85, skin, dirt, -4))
    p.append(grass(205, 412, 480, 110, ["#2a1e34", "#20162a"] if dark else ["#3a2a40", "#2c1e34"]))
    # bushes with eyes blinking in the dark
    p.append(f'<path d="M-30 420c-4 -22 18 -30 28 -18c8 -14 30 -8 30 8c10 -2 16 8 12 18zM350 424c-2 -18 14 -24 22 -14c6 -10 24 -6 24 6c8 0 12 6 10 14z" fill="{sil}"/>')
    r = random.Random(208)
    eyes = []
    for (x, y, c) in [(-4, 408, "#ffd23a"), (14, 404, "#ff3a1a"), (372, 412, "#c8ff3a"), (390, 410, "#ffd23a")]:
        dur, beg = r.uniform(3, 6), r.uniform(0, 4)
        blink = f'<animate attributeName="ry" values="2.2;2.2;0.2;2.2;2.2" keyTimes="0;0.9;0.94;0.98;1" dur="{f(dur)}s" begin="-{f(beg)}s" repeatCount="indefinite"/>'
        eyes.append(f'<ellipse cx="{x - 3}" cy="{y}" rx="2.4" ry="2.2" fill="{c}" transform="rotate(12 {x - 3} {y})">{blink}</ellipse>'
                    f'<ellipse cx="{x + 3}" cy="{y}" rx="2.4" ry="2.2" fill="{c}" transform="rotate(-12 {x + 3} {y})">{blink}</ellipse>')
    p.append(motion("".join(eyes)))
    # jack-o'-lanterns
    for (x, y, s) in [(500, 440, 1), (540, 452, .75), (-30, 474, .75), (-250, 450, .8), (606, 350, .55), (650, 352, .5), (700, 348, .6),
                      (582, 448, .9), (626, 458, .7), (680, 444, 1.05), (220, 470, .7), (20, 466, .8), (-320, 470, .9), (-130, 472, .65)]:
        p.append(jack(x, y, s, dark, True))
    # trick-or-treaters on their way to the house, each with a pumpkin bucket
    def sweets(x: float, y: float, seed: int) -> str:
        """A different heap of sweets in each pail: twist-wrapped candies, a lollipop or two,
        a chocolate bar, a candy corn."""
        r = random.Random(seed)
        out = []
        if r.random() < .8:  # lollipop
            lx, c = x + r.uniform(-4, 4), r.choice(["#e8384a", "#3aa0d8", "#8a4ad8", "#3aa060"])
            out.append(f'<path d="M{f(lx)} {y - 9}l{f(r.uniform(-1.5, 1.5))} -7" stroke="#f2eee6" stroke-width=".7"/><circle cx="{f(lx)}" cy="{y - 16.2}" r="2.2" fill="{c}"/>'
                       f'<path d="M{f(lx - 1.5)} {y - 16.2}a1.5 1.5 0 0 1 3 0" stroke="#fff" stroke-width=".6" fill="none"/>')
        if r.random() < .6:  # chocolate bar
            cx = x + r.uniform(-4, 1)
            out.append(f'<path d="M{f(cx)} {y - 9.4}l3.6 -3.4l2.4 2.6l-3.6 3.4z" fill="#5a3418"/><path d="M{f(cx + .8)} {y - 10.6}l3 -2.8" stroke="{r.choice(["#c8a060", "#e8384a", "#3aa0d8"])}" stroke-width=".8"/>')
        for _ in range(r.randint(2, 4)):  # wrapped candies
            cx, cy, c = x + r.uniform(-4.6, 4.6), y - 9 - r.uniform(0, 2), r.choice(["#ffd23a", "#3aa0d8", "#ff4a8a", "#6ad08a", "#ff8a2a", "#c89aff"])
            out.append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="1.5" ry="1.1" fill="{c}"/><path d="M{f(cx - 1.5)} {f(cy)}l-1.1 -.8v1.6zM{f(cx + 1.5)} {f(cy)}l1.1 -.8v1.6z" fill="{c}"/>')
        if r.random() < .5:  # candy corn
            cx = x + r.uniform(-3, 3)
            out.append(f'<path d="M{f(cx - 1.4)} {y - 9}l1.4 -3.6l1.4 3.6z" fill="#ffffff"/><path d="M{f(cx - 1.4)} {y - 9}h2.8l-.5 -1.2h-1.8z" fill="#f2a516"/>')
        return "".join(out)

    def bucket(x: float, y: float, kind: str = "pumpkin", seed: int = 0) -> str:
        """A trick-or-treat pail, a different one for each child, heaped with sweets: a plastic
        jack-o'-lantern, a ghost pail, a little cauldron, a monster pail or a drawstring bag."""
        handle = f'<path d="M{x - 6.4} {y - 8}q.4 -9 6.4 -9.4q6 .4 6.4 9.4" stroke="#1a1a1a" stroke-width="1" fill="none"/>'
        if kind == "bag":  # a velvet drawstring bag, gathered at the neck
            return (sweets(x, y, seed)
                    + f'<path d="M{x - 4} {y - 10}q-5 4 -4 9q1 2 8 2q7 0 8 -2q1 -5 -4 -9q-4 1 -8 0z" fill="#6a2a9a"/>'
                    + f'<path d="M{x - 4} {y - 10}q4 1.6 8 0" stroke="#e0bc4a" stroke-width="1" fill="none"/><path d="M{x + 3} {y - 9.4}q3 3 1 6" stroke="#e0bc4a" stroke-width=".7" fill="none"/>'
                    + f'<path d="M{x - 2} {y - 7}q-2 3 -1 6M{x + 2} {y - 7}q1 3 2 5" stroke="#4a1a72" stroke-width=".7" fill="none"/>'
                    + f'<path d="M{x - 1.6} {y - 5}l.5 1.2l1.3 .1l-1 .8l.3 1.3l-1.1 -.7l-1.1 .7l.3 -1.3l-1 -.8l1.3 -.1z" fill="#ffd23a"/>')
        if kind == "cauldron":  # a little black cauldron on three feet
            return (handle + sweets(x, y, seed)
                    + f'<path d="M{x - 7.4} {y - 8.4}q-1 8 7.4 8.6q8.4 -.6 7.4 -8.6z" fill="#22222a"/>'
                    + f'<path d="M{x - 8} {y - 8.6}h16v1.6h-16z" fill="#34343e"/><path d="M{x - 5} {y - 6}q-.4 3 .6 4.6" stroke="#5a5a68" stroke-width=".8" fill="none"/>'
                    + f'<path d="M{x - 4} {y}l-1 1.6M{x + 4} {y}l1 1.6M{x} {y + .2}v1.6" stroke="#22222a" stroke-width="1.2" stroke-linecap="round"/>'
                    + f'<path d="M{x - 6} {y - 8.8}q2 -1.4 4 0q2 -1.6 4 0q2 -1.4 4 0" stroke="#6ad08a" stroke-width="1" fill="none" opacity="0.8"/>')
        body, line, face = {"ghost": ("#f4f2f8", "#cfc8dc", "#2a2a3a"), "monster": ("#7ab062", "#4a7a3a", "#1a2a14")}.get(kind, ("#f07a22", "#c85a10", "#2a1208"))
        if kind == "ghost":
            mouth = f'<ellipse cx="{x}" cy="{y - 3}" rx="1.2" ry="1.6" fill="{face}"/>'
            eyes = f'<ellipse cx="{x - 2.2}" cy="{y - 5.6}" rx="1" ry="1.4" fill="{face}"/><ellipse cx="{x + 2.2}" cy="{y - 5.6}" rx="1" ry="1.4" fill="{face}"/>'
        elif kind == "monster":
            mouth = f'<path d="M{x - 3.4} {y - 3}h6.8M{x - 2} {y - 3.8}v1.6M{x} {y - 3.8}v1.6M{x + 2} {y - 3.8}v1.6" stroke="{face}" stroke-width=".7"/>'
            eyes = (f'<circle cx="{x - 2.2}" cy="{y - 5.6}" r=".9" fill="{face}"/><circle cx="{x + 2.2}" cy="{y - 5.6}" r=".9" fill="{face}"/>'
                    f'<path d="M{x - 6.6} {y - 5}h-1.4M{x + 6.6} {y - 5}h1.4" stroke="#8a8a96" stroke-width="1.6"/><path d="M{x - 4.4} {y - 7.6}h8.8" stroke="{face}" stroke-width="1"/>')
        else:
            mouth = f'<path d="M{x - 3.8} {y - 3}q3.8 3 7.6 0l-1 .1l-.8 .9l-.8 -.8l-1 .9l-1 -.9l-.8 .8l-.8 -.9z" fill="{face}"/>'
            eyes = f'<path d="M{x - 3.6} {y - 5}l1.4 -1.8l1.4 1.8zM{x + .8} {y - 5}l1.4 -1.8l1.4 1.8z" fill="{face}"/>'
        return (handle + sweets(x, y, seed)
                + f'<path d="M{x - 6.6} {y - 8.6}q-1.4 8.6 6.6 8.8q8 -.2 6.6 -8.8z" fill="{body}"/>'
                + (f'<path d="M{x - 3} {y - 8.4}q-1 4.4 .2 8.2M{x + 3} {y - 8.4}q1 4.4 -.2 8.2" stroke="{line}" stroke-width=".6" fill="none"/>' if kind == "pumpkin" else "")
                + f'<path d="M{x + 2} {y - 8.6}h4.6q1 6 -4 8.4q2 -4 -.6 -8.4z" fill="#000" opacity="0.14"/>'
                + f'<path d="M{x - 6.6} {y - 8.6}h13.2" stroke="{line}" stroke-width="1.1" stroke-linecap="round"/>'
                + f'<path d="M{x - 5} {y - 7}q-.6 3 .2 5" stroke="#ffffff" stroke-width=".7" fill="none" opacity="0.4"/>'
                + eyes + mouth
                + f'<circle cx="{x - 6.4}" cy="{y - 8.2}" r=".7" fill="#1a1a1a"/><circle cx="{x + 6.4}" cy="{y - 8.2}" r=".7" fill="#1a1a1a"/>')

    import people as PE  # noqa: PLC0415 — people.py builds on this module

    F = PE.F

    kid_skins = (["#f2c8a0", "#c4875a", "#e0ae84", "#6e4226", "#f0c49a"] if not dark else ["#c8a080", "#9a6a48", "#b88a68", "#5a3a24", "#c4a080"])

    def witch_kid(x, foot):
        h = 60
        u = h / 100
        hy = foot - 85 * u

        def cape(hr, hl, _u):
            return (f'<path d="M{F(x - 8 * u)} {F(foot - 72 * u)}C{F(x - 16 * u)} {F(foot - 50 * u)} {F(x - 16 * u)} {F(foot - 20 * u)} {F(x - 13 * u)} {F(foot - 8 * u)}'
                    f'H{F(x + 13 * u)}C{F(x + 16 * u)} {F(foot - 20 * u)} {F(x + 16 * u)} {F(foot - 50 * u)} {F(x + 8 * u)} {F(foot - 72 * u)}z" fill="#3a1258"/>')

        def broom(hr, hl, _u):
            bx, by = hr
            return (f'<path d="M{F(bx - 2)} {F(by - 30)}L{F(bx + 8)} {F(by + 22)}" stroke="#7a5030" stroke-width="1.8" stroke-linecap="round"/>'
                    f'<path d="M{F(bx + 6)} {F(by + 14)}l-4 14l6 2l8 -2l-4 -14z" fill="#d8a84e"/><path d="M{F(bx + 4)} {F(by + 18)}l1 10M{F(bx + 9)} {F(by + 18)}l2 10" stroke="#a87a30" stroke-width=".6"/>'
                    f'<path d="M{F(bx + 5)} {F(by + 15)}h7" stroke="#7a4a22" stroke-width="1.6"/>'
                    f'<g transform="translate({F(hl[0])} {F(hl[1] + 2)}) scale(1.3)">{bucket(0, 14, "cauldron", 2)}</g>')
        o = PE.figure(x, foot, h, "#6a2a9a", "#1a1218", kid_skins[0], "#e0702e", kind="child", dress=-12, pose=((6, -48), "down"), hair_style="braids",
                      shoes="#1a1218", dark=dark, hold_back=cape, hold=broom, cast=False)
        o += "".join(f'<path d="M{F(x - 5.6 * u + k * 1.4 * u)} {F(foot - (20 - k * 4) * u)}l.6 1.3 1.4.1-1.1.9.4 1.4-1.3-.8-1.2.8.4-1.4-1.1-.9 1.4-.1z" fill="#ffd23a"/>' for k in range(3))
        o += "".join(f'<path d="M{F(x + sg * 4.2 * u - 2.4 * u)} {F(foot - (k * 4 + 6) * u)}h{F(4.8 * u)}" stroke="#6a2a9a" stroke-width="{F(1.2 * u)}"/>' for sg in (-1, 1) for k in range(3))
        t = hy - 6.4 * u
        o += (f'<ellipse cx="{F(x)}" cy="{F(t)}" rx="{F(14 * u)}" ry="{F(2.6 * u)}" fill="#1e1626"/>'
              f'<path d="M{F(x - 7 * u)} {F(t)}L{F(x - 1 * u)} {F(t - 20 * u)}Q{F(x + 3 * u)} {F(t - 27 * u)} {F(x + 10 * u)} {F(t - 25 * u)}Q{F(x + 4 * u)} {F(t - 22 * u)} {F(x + 2 * u)} {F(t - 18 * u)}L{F(x + 7 * u)} {F(t)}z" fill="#1e1626"/>'
              f'<path d="M{F(x - 6.6 * u)} {F(t - 1.4 * u)}h{F(13.2 * u)}l{F(-.4 * u)} {F(-2.4 * u)}h{F(-12.4 * u)}z" fill="#9a4ad8"/>'
              f'<path d="M{F(x - 1.4 * u)} {F(t - 4 * u)}h{F(2.8 * u)}v{F(2.8 * u)}h{F(-2.8 * u)}z" fill="none" stroke="#e0bc4a" stroke-width="{F(.5 * u)}"/>')
        return o

    def skeleton_kid(x, foot):
        h = 60
        u = h / 100
        bone = "#f2eee6"

        def pail(hr, hl, _u):
            return f'<g transform="translate({F(hr[0])} {F(hr[1] + 2)}) scale(1.3)">{bucket(0, 14, "pumpkin", 3)}</g>'
        o = PE.figure(x, foot, h, "#141018", "#141018", kid_skins[1], "#1a1210", kind="child", pose=("forward", "down"), hair_style="short", shoes="#0a080c",
                      dark=False, cast=False, hold=pail)
        X = lambda v: F(x + v * u)  # noqa: E731
        Y = lambda v: F(foot + v * u)  # noqa: E731
        o += (f'<path d="M{X(0)} {Y(-70)}V{Y(-46)}" stroke="{bone}" stroke-width="{F(1.4 * u)}" stroke-dasharray="{F(1.6 * u)} {F(.6 * u)}"/>'
              + "".join(f'<path d="M{X(-1)} {Y(-66 + k * 4)}q{F(-5 * u)} 0 {F(-6 * u)} {F(2.4 * u)}M{X(1)} {Y(-66 + k * 4)}q{F(5 * u)} '
                  f'0 {F(6 * u)} {F(2.4 * u)}" stroke="{bone}" stroke-width="{F(1.2 * u)}" fill="none" stroke-linecap="round"/>' for k in range(4))
              + f'<path d="M{X(0)} {Y(-46)}q{F(-2 * u)} {F(-1.6 * u)} {F(-6 * u)} {F(-.6 * u)}q{F(-1 * u)} {F(3 * u)} {F(1 * u)} {F(4 * u)}q{F(3 * u)} 0 {F(5 * u)} '
                  f'{F(-1.6 * u)}q{F(2 * u)} {F(1.6 * u)} {F(5 * u)} {F(1.6 * u)}q{F(2 * u)} {F(-1 * u)} {F(1 * u)} {F(-4 * u)}q{F(-4 * u)} {F(-1 * u)} {F(-6 * u)} {F(.6 * u)}z" fill="{bone}"/>'
              + "".join(f'<path d="M{X(sg * 3.8)} {Y(-38)}V{Y(-24)}M{X(sg * 3.6)} {Y(-19)}V{Y(-5)}" stroke="{bone}" stroke-width="{F(1.3 * u)}" '
                  f'stroke-linecap="round"/><circle cx="{X(sg * 3.7)}" cy="{Y(-21.5)}" r="{F(1.2 * u)}" fill="{bone}"/>' for sg in (-1, 1)))
        # face paint: a white skull with dark sockets and stitched teeth
        hy = foot - 85 * u
        o += (f'<path d="M{F(x - 7 * u)} {F(hy - 2 * u)}C{F(x - 7 * u)} {F(hy - 10 * u)} {F(x + 7 * u)} {F(hy - 10 * u)} {F(x + 7 * u)} {F(hy - 2 * u)}C{F(x + 7 * u)} {F(hy + 4 * u)} {F(x + 4 * u)} {F(hy + 8 * u)} {F(x)} {F(hy + 8.4 * u)}'
              f'C{F(x - 4 * u)} {F(hy + 8 * u)} {F(x - 7 * u)} {F(hy + 4 * u)} {F(x - 7 * u)} {F(hy - 2 * u)}z" fill="#f2eee6" opacity=".92"/>'
              f'<ellipse cx="{F(x - 3 * u)}" cy="{F(hy + .6 * u)}" rx="{F(2.4 * u)}" ry="{F(2.2 * u)}" fill="#141018"/><ellipse cx="{F(x + 3 * u)}" cy="{F(hy + .6 * u)}" rx="{F(2.4 * u)}" ry="{F(2.2 * u)}" fill="#141018"/>'
              f'<circle cx="{F(x - 2.8 * u)}" cy="{F(hy + .4 * u)}" r="{F(.7 * u)}" fill="#fff"/><circle cx="{F(x + 3.2 * u)}" cy="{F(hy + .4 * u)}" r="{F(.7 * u)}" fill="#fff"/>'
              f'<path d="M{F(x)} {F(hy + 3 * u)}l{F(-.9 * u)} {F(1.8 * u)}h{F(1.8 * u)}z" fill="#141018"/>'
              f'<path d="M{F(x - 3.4 * u)} {F(hy + 6 * u)}h{F(6.8 * u)}' + "".join(f"M{F(x + k * 1.1 * u)} {F(hy + 5 * u)}v{F(2 * u)}" for k in range(-3, 4)) + f'" stroke="#141018" stroke-width="{F(.4 * u)}"/>')
        return o

    def vampire_kid(x, foot):
        h = 60
        u = h / 100

        def X(v):
            return F(x + v * u)

        def Y(v):
            return F(foot + v * u)

        def cape(hr, hl, _u):
            # a wide cape spread behind the body: black outside, red satin lining between its edges
            return (f'<path d="M{X(-9)} {Y(-72)}C{X(-20)} {Y(-56)} {X(-28)} {Y(-24)} {X(-27)} {Y(-3)}Q{X(-20)} {Y(-7)} {X(-14)} {Y(-3)}'
                    f'H{X(14)}Q{X(20)} {Y(-7)} {X(27)} {Y(-3)}C{X(28)} {Y(-24)} {X(20)} {Y(-56)} {X(9)} {Y(-72)}z" fill="#141018"/>'
                    f'<path d="M{X(-8)} {Y(-70)}C{X(-17)} {Y(-54)} {X(-23)} {Y(-26)} {X(-23)} {Y(-6)}Q{X(-18)} {Y(-9)} {X(-14)} {Y(-5)}'
                    f'H{X(14)}Q{X(18)} {Y(-9)} {X(23)} {Y(-6)}C{X(23)} {Y(-26)} {X(17)} {Y(-54)} {X(8)} {Y(-70)}z" fill="#a0202a"/>'
                    f'<path d="M{X(-18)} {Y(-40)}Q{X(-20)} {Y(-20)} {X(-19)} {Y(-7)}M{X(18)} {Y(-40)}Q{X(20)} {Y(-20)} {X(19)} {Y(-7)}" stroke="#d04050" stroke-width="{F(.8 * u)}" fill="none" opacity=".7"/>')

        def bag(hr, hl, _u):
            return f'<g transform="translate({F(hl[0])} {F(hl[1] + 2)})">{bucket(0, 14, "bag", 4)}</g>'
        o = PE.figure(x, foot, h, "#1a1a24", "#1a1a24", "#ece4dc", "#141018", kind="child", pose=("down", "forward"), hair_style="short", shoes="#0a080c",
                      dark=dark, hold_back=cape, hold=bag, cast=False)
        hy = foot - 85 * u
        # red waistcoat with gold buttons over a white shirt and jabot, a tall pointed collar, a widow's peak and fangs
        o += (f'<path d="M{X(-5.6)} {Y(-70)}L{X(-6.4)} {Y(-52)}Q{X(0)} {Y(-49)} {X(6.4)} {Y(-52)}L{X(5.6)} {Y(-70)}z" fill="#b0222e"/>'
              f'<path d="M{X(-5.6)} {Y(-70)}L{X(-6.4)} {Y(-52)}Q{X(-3)} {Y(-50.6)} {X(-1)} {Y(-50.4)}V{Y(-70)}z" fill="#ffffff" opacity=".12"/>'
              f'<path d="M{X(-3)} {Y(-71)}L{X(0)} {Y(-60)}L{X(3)} {Y(-71)}z" fill="#f2eee6"/>'
              f'<path d="M{X(0)} {Y(-70)}l{F(-2.2 * u)} {F(4 * u)} {F(2.2 * u)} {F(1.4 * u)} {F(2.2 * u)} {F(-1.4 * u)}z" fill="#ffffff"/>'
              + "".join(f'<circle cx="{X(0)}" cy="{Y(v)}" r="{F(.7 * u)}" fill="#e0bc4a"/>' for v in (-58, -55))
              + f'<path d="M{X(-7)} {Y(-71)}L{X(-14)} {F(hy - 3 * u)}L{X(-5)} {Y(-76)}zM{X(7)} {Y(-71)}L{X(14)} {F(hy - 3 * u)}L{X(5)} {Y(-76)}z" fill="#141018"/>'
              f'<path d="M{X(-6.6)} {Y(-72)}L{X(-12)} {F(hy - 1 * u)}L{X(-5.4)} {Y(-75.6)}zM{X(6.6)} {Y(-72)}L{X(12)} {F(hy - 1 * u)}L{X(5.4)} {Y(-75.6)}z" fill="#a0202a"/>'
              f'<path d="M{X(-1.6)} {F(hy + 5.6 * u)}l{F(.5 * u)} {F(1.6 * u)} {F(.5 * u)} {F(-1.6 * u)}zM{X(.6)} {F(hy + 5.6 * u)}l{F(.5 * u)} {F(1.6 * u)} {F(.5 * u)} {F(-1.6 * u)}z" fill="#fff"/>'
              f'<path d="M{X(-7)} {F(hy - 4 * u)}Q{X(0)} {F(hy - 8 * u)} {X(7)} {F(hy - 4 * u)}L{X(0)} {F(hy - 1 * u)}z" fill="#141018"/>')
        return o

    def pumpkin_kid(x, foot):
        h = 60
        u = h / 100

        def pail(hr, hl, _u):
            return f'<g transform="translate({F(hr[0])} {F(hr[1] + 2)}) scale(1.3)">{bucket(0, 14, "monster", 5)}</g>'
        o = PE.figure(x, foot, h, "#2f7a2a", "#1a3a10", kid_skins[2], "#6a3a1a", kind="child", pose=("forward", "down"), hair_style="short", shoes="#1a3a10",
                      dark=dark, cast=False, hold=pail)
        cy = foot - 52 * u
        o += (f'<ellipse cx="{F(x)}" cy="{F(cy)}" rx="{F(15 * u)}" ry="{F(14 * u)}" fill="#f07a22"/>'
              + "".join(f'<path d="M{F(x + k * 5 * u)} {F(cy - 13.5 * u)}q{F(k * 3 * u)} {F(13.5 * u)} 0 {F(27 * u)}" stroke="#c85a10" stroke-width="{F(.9 * u)}" fill="none"/>' for k in (-2, -1, 1, 2))
              + f'<path d="M{F(x - 6 * u)} {F(cy - 2 * u)}l{F(2.6 * u)} {F(-3.6 * u)} {F(2.6 * u)} {F(3.6 * u)}zM{F(x + .8 * u)} {F(cy - 2 * u)}l{F(2.6 * u)} {F(-3.6 * u)} {F(2.6 * u)} {F(3.6 * u)}z" fill="#2a1208"/>'
              f'<path d="M{F(x - 7 * u)} {F(cy + 4 * u)}q{F(7 * u)} {F(6 * u)} {F(14 * u)} 0l{F(-2 * u)} {F(.6 * u)}l{F(-1.6 * u)} '
              f'{F(1.6 * u)}l{F(-1.6 * u)} {F(-1.6 * u)}l{F(-2 * u)} {F(1.8 * u)}l{F(-2 * u)} {F(-1.8 * u)}l{F(-1.6 * u)} {F(1.6 * u)}z" fill="#2a1208"/>'
              f'<ellipse cx="{F(x - 6 * u)}" cy="{F(cy - 7 * u)}" rx="{F(4 * u)}" ry="{F(3 * u)}" fill="#fff" opacity=".18"/>')
        hy = foot - 85 * u
        o += (f'<path d="M{F(x - 8 * u)} {F(hy - 5 * u)}q{F(8 * u)} {F(-8 * u)} {F(16 * u)} 0q{F(-8 * u)} {F(-2 * u)} {F(-16 * u)} 0z" fill="#2f7a2a"/>'
              f'<path d="M{F(x)} {F(hy - 9 * u)}q{F(2 * u)} {F(-6 * u)} {F(6 * u)} {F(-6 * u)}" stroke="#2f7a2a" stroke-width="{F(2 * u)}" fill="none" stroke-linecap="round"/>')
        return o

    kids = [
        # little ghost: a sheet with folds and a soft shade, sneakers peeking out, a round "oh" face
        f'<g transform="translate(380 476) scale(1.3)">'
        f'<path d="M-6.5 0h5q1 0 1 -1.5v-2h-5.5q-1.5 0 -1.5 2zM1.5 0h5q1.5 0 1.5 -2l-0.5 -1.5h-6z" fill="#2a2a40"/>'
        f'<path d="M-6.5 -0.6h5.6M1.6 -0.6h5.6" stroke="#f2eee6" stroke-width="0.6"/>'
        f'<path d="M-11 -3Q-13 -18 -10 -26Q-6 -33 0 -33Q6 -33 10 -26Q13 -18 11.5 -3Q9.5 -6 7.5 -3.5Q5.5 -6.5 3.5 -3Q1.5 -6.5 -0.5 -3.2Q-2.5 -6.5 -4.5 -3.2Q-6.5 -6 -8.5 -3.6Q-9.8 -5 -11 -3Z" fill="#f8f6fb"/>'
        f'<path d="M4 -32Q11 -28 11 -14Q11.6 -7 11.5 -3Q9.5 -6 7.5 -3.5Q8.5 -16 4 -32Z" fill="#d8d2e6"/>'
        f'<path d="M-6 -12Q-4 -8 -4.5 -3.4M2 -13Q3 -8 3.5 -3.2M6 -18Q7.5 -12 7.5 -4" stroke="#cec6e0" stroke-width="0.9" fill="none"/>'
        f'<path d="M-10.5 -14Q-15 -12 -15.5 -8Q-12.5 -9.5 -10.8 -10Z" fill="#f8f6fb"/>'  # arm under the sheet holding the bucket
        f'<ellipse cx="-4" cy="-22" rx="2.2" ry="3" fill="#1a1a2a"/><ellipse cx="4" cy="-22" rx="2.2" ry="3" fill="#1a1a2a"/>'
        f'<circle cx="-3.3" cy="-23.2" r="0.7" fill="#fff"/><circle cx="4.7" cy="-23.2" r="0.7" fill="#fff"/>'
        f'<ellipse cx="0" cy="-16.5" rx="1.6" ry="2" fill="#1a1a2a"/>'
        f'<circle cx="-6.5" cy="-18.5" r="1.4" fill="#ff9ab0" opacity="0.5"/><circle cx="6.5" cy="-18.5" r="1.4" fill="#ff9ab0" opacity="0.5"/>'
        f'<path d="M-6 -29Q-2 -31.5 2 -31" stroke="#fff" stroke-width="1" opacity="0.8" fill="none" stroke-linecap="round"/>{bucket(-15, -6, "ghost", 1)}</g>',
        witch_kid(418, 478),
        skeleton_kid(456, 476),
        vampire_kid(330, 478),
        pumpkin_kid(-196, 478),
    ]
    p.append("".join(kids))
    # thick fog crawling over the graveyard
    r = random.Random(206)
    defs.append(rad("fog" + k, [(0, fog, .26 if dark else .4), (.6, fog, .12 if dark else .18), (1, fog, 0)]))  # soft-edged banks
    p.append(motion("".join(f'<ellipse cx="{_n(x)}" cy="{_n(y)}" rx="{_n(r.uniform(110, 190))}" ry="{_n(r.uniform(12, 20))}" fill="url(#fog{k})">'
                            f'<animate attributeName="cx" values="{_n(x)};{_n(x + 70)};{_n(x)}" dur="{f(r.uniform(14, 22))}s" repeatCount="indefinite"/></ellipse>'
                            for x, y in [(r.uniform(X0, 600), r.uniform(426, 474)) for _ in range(9)])))
    # wailing ghosts drifting among the graves
    ghost, hollow = ("#f2eef8", "#1a0e20") if not dark else ("#d8e4ff", "#05030a")
    for (gx, gy, s, dx, dur) in [(80, 360, 1.2, 70, 11), (-200, 380, .9, 90, 14), (260, 330, .8, -60, 9)]:
        p.append(motion(f'<g transform="translate({gx} {gy})"><animateTransform attributeName="transform" type="translate" '
                        f'values="{gx} {gy};{gx + dx / 2} {gy - 16};{gx + dx} {gy};{gx + dx / 2} {gy + 8};{gx} {gy}" dur="{dur}s" repeatCount="indefinite"/>'
                        f'<g transform="scale({s})" fill="{ghost}" opacity="0.72"><animate attributeName="opacity" values="0.72;0.35;0.72" dur="{f(dur / 3)}s" repeatCount="indefinite"/>{ghost_shape(hollow)}</g></g>'))
    # a witch crossing the moon, low enough to stay clear of the dashboard header, and bats
    p.append(motion('<g transform="translate(470 160)"><animateTransform attributeName="transform" type="translate" '
                    'values="760 196;470 160;-380 104" dur="36s" begin="-12s" repeatCount="indefinite"/>'
                    f'<g transform="scale(2)">{witch()}</g></g>'))
    r = random.Random(207)
    p.append("".join(flapping(r.uniform(380, 660), r.uniform(110, 250), r.uniform(.7, 1.3), sil, bat, r.uniform(-280, -120), r.uniform(9, 15), r.uniform(0, 15), .22)
                     for _ in range(10)))
    return svg("".join(p), "".join(defs))


SCENES = {
    "spring": lambda dark: spring(dark),
    "summer": summer,
    "autumn": autumn,
    "winter": winter,
    "easter": lambda dark: spring(dark, easter=True),
    "new-year": newyear,
    "birthday": birthday,
    "valentine": valentine,
    "st-patrick": stpatrick,
    "halloween": halloween,
}


def render(scene, dark: bool, layer: str) -> str:
    """One layer of a scene: "base" (still scenery), "motion" (moving parts, may be "") or "all"."""
    global LAYER
    previous, LAYER = LAYER, layer
    for hook in RESET_HOOKS:
        hook()
    try:
        return scene(dark)
    finally:
        LAYER = previous

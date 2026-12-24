"""The houses and trees of the scenes: complete façades, by day and by night.

Six houses — the snowy chalet (winter), the Breton longhouse (summer, with its lighthouse and the keeper's cottage), the stone farmhouse (spring), the
farm and its barn (autumn), the mobile home (Father's Day) and the blue solar house (Mother's Day) — and
the trees around them. Each drawing is made once by day and once by night: at night the same drawing goes
through `night()`, which darkens every colour but those of the lit windows and lanterns (`LIT`).

`art(name, x, y, scale, dark)` places one in a scene. Drawings are in their own units; small repeated parts
(stones, slates, tiles, leaves) are gathered in one path per colour, which keeps the theme file small.
"""
from __future__ import annotations

import math
import re
from functools import cache

LIT = {"#ffe39a", "#ffe08a", "#ffe9a6", "#ffe680", "#fff0a0", "#ffd94a", "#ffcf70", "#ffb44a"}
# snow keeps its glow under the moon
SNOW = {"#fff": "#c6d2e3", "#ffffff": "#c6d2e3", "#e4edf6": "#a9b8cf", "#dbe8f4": "#b3c1d6", "#b9cfe6": "#7f93b3", "#dcedfa": "#a9bdd8"}
LAMPLIT = {"tulip-tub", "yule-goat", "guitar", "drums", "accordion", "painting", "painting-autumn", "pendant", "pendant-copper", "copper-pans", "carnival-float", "ofrenda", "marigold-pot",
           "wedding-table", "kitchen", "jar-shelf", "retriever", "park-bench", "rockets", "laid-cloth", "iftar", "stall", "party-boat", "parade-truck", "blanket-0", "blanket-1", "blanket-2", "blanket-3"}
GRANITE = ["#a9a39a", "#bcb5aa", "#968f86", "#c6bfb3", "#b0a08e", "#d0c8ba"]


# ----------------------------------------------------------------------------- helpers
def n(v: float) -> str:
    return f"{v:.1f}".removesuffix(".0")


class Rng:
    """A small seeded generator: the drawings never change from one Python version to the next."""

    def __init__(self, seed: int) -> None:
        self.s = seed

    def __call__(self) -> float:
        self.s = self.s * 16807 % 2147483647
        return self.s / 2147483647

    def pick(self, items):
        return items[int(self() * len(items))]


class Ink:
    """Shapes gathered by paint: one path per colour, in the order the colours first appear."""

    def __init__(self) -> None:
        self.d: dict[str, list[str]] = {}

    def add(self, color: str, path: str) -> None:
        self.d.setdefault(color, []).append(path)

    def fill(self, extra: str = "") -> str:
        return "".join(f'<path d="{"".join(p)}" fill="{c}"{extra}/>' for c, p in self.d.items())


def rect(x, y, w, h) -> str:
    return f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z"


def oval(x, y, rx, ry) -> str:
    return f"M{n(x - rx)} {n(y)}a{n(rx)} {n(ry)} 0 1 0 {n(2 * rx)} 0a{n(rx)} {n(ry)} 0 1 0 {n(-2 * rx)} 0"


def night(svg: str, snow: bool = False, lamplight: bool = False) -> str:
    """The drawing by moonlight: colours sink towards blue, lit windows and lanterns stay as they are. By `lamplight` (a room, a stage, a feast) they only dim."""
    def sink(m: re.Match) -> str:
        h = m.group(0).lower()
        if h in LIT:
            return h
        if snow and h in SNOW:
            return SNOW[h]
        if len(h) == 4:
            h = "#" + "".join(c * 2 for c in h[1:])
        v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
        g = sum(v) / 3
        return "#" + "".join(f"{round((c * .82 + g * .18) * k + o):02x}" for c, k, o in zip(v, (.74, .7, .72) if lamplight else (.42, .45, .55), (4, 4, 10) if lamplight else (6, 9, 20), strict=True))
    return re.sub(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", sink, svg)


def vert(gid: str, a: str, b: str) -> str:
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'


def spill_def(u: str) -> str:
    return f'<linearGradient id="{u}sp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffcf70" stop-opacity=".42"/><stop offset="1" stop-color="#ffcf70" stop-opacity="0"/></linearGradient>'


def spill(x, w, y, h, u) -> str:
    """The light of a door or a window falling on the ground: a fading beam, never a disc."""
    return f'<path d="M{x} {y}h{w}l{n(h * .7)} {h}H{n(x - h * .7)}Z" fill="url(#{u}sp)"/>'


def stones(x, y, w, h, seed, colors, sw=24, sh=11, mortar="#cfc2a8") -> str:
    """A wall of coursed stone."""
    r, ink = Rng(seed), Ink()
    row, b = 0, 0
    while b < h:
        a = -sw / 2 if row % 2 else 0
        while a < w:
            p, q, hh = max(0, a + .8), min(w, a + sw - .8 - r() * 2), min(sh - 1.4, h - b)
            if q - p > 1.5 and hh > 1:
                ink.add(r.pick(colors), rect(x + p, y + b + .7, q - p, hh))
            a += sw
        b += sh
        row += 1
    return f'<path d="{rect(x, y, w, h)}" fill="{mortar}"/>' + ink.fill()


def lantern(x, y, on) -> str:
    glass = "#ffe39a" if on else "#e3e9ef"
    return (f'<path d="M{x - 9} {y - 11}H{x}V{y - 8}" stroke="#2b313c" stroke-width="2.2" fill="none"/><path d="M{x - 5} {y - 7}H{x + 5}L{x + 3.5} {y + 6}H{x - 3.5}Z" fill="{glass}" stroke="#2b313c" stroke-width="1.6"/>'
            f'<path d="M{x - 7} {y - 7}L{x} {y - 13}L{x + 7} {y - 7}Z" fill="#2b313c"/>')


def smoke(x, y, on) -> str:
    return f'<path d="{oval(x, y, 5, 5)}{oval(x + 7, y - 7, 6.5, 6.5)}{oval(x + 17, y - 13, 8, 8)}" fill="#fff" opacity=".7"/>' if on else ""


def flowers(x, y, w, h, seed, colors, leaf="#4f8a44") -> str:
    """A flowering bush: leaves, blooms, a light on each bloom."""
    r, ink, lit = Rng(seed), Ink(), []
    leaves = []
    for _ in range(16):
        a, b = r() * w, r() * h * .7
        t = (r() * 90 - 45) * math.pi / 180
        dx, dy = math.cos(t) * 2.4, math.sin(t) * 2.4
        leaves.append(f"M{n(x + a - dx)} {n(y - b - 1 - dy)}l{n(2 * dx)} {n(2 * dy)}")
    for _ in range(round(w / 5)):
        a, b = 4 + r() * (w - 8), h * .3 + r() * h * .6
        ink.add(r.pick(colors), oval(x + a, y - b, 5.2, 5.2))
        lit.append(oval(x + a - 1.5, y - b - 1.5, 2.2, 2.2))
    return (f'<ellipse cx="{n(x + w / 2)}" cy="{n(y - h * .42)}" rx="{n(w / 2)}" ry="{n(h * .52)}" fill="{leaf}"/><path d="{"".join(leaves)}" stroke="#6ba65a" stroke-width="4.6" stroke-linecap="round"/>'
            + ink.fill() + f'<path d="{"".join(lit)}" fill="#fff" opacity=".35"/>')


def window(x, y, w, h, on, frame="#ffffff", nx=2, ny=3) -> str:
    """A window with small panes: the sky and net curtains by day, a warm room by night."""
    s = f'<path d="{rect(x - 3, y - 3, w + 6, h + 6)}" fill="{frame}"/><path d="{rect(x, y, w, h)}" fill="{"#ffe08a" if on else "#a9cbe2"}"/>'
    if on:
        s += (f'<path d="M{x} {y}h{n(w * .3)}q{n(-w * .05)} {n(h * .6)} {n(-w * .3)} {n(h * .8)}ZM{x + w} {y}h{n(-w * .3)}q{n(w * .05)} {n(h * .6)} {n(w * .3)} {n(h * .8)}Z'
              f'M{x} {y + h}v{n(-h * .16)}h{w}v{n(h * .16)}Z" fill="#ffb44a" opacity=".55"/>')
    else:
        s += (f'<path d="M{x} {y + h}V{n(y + h * .62)}L{x + w} {n(y + h * .42)}V{y + h}Z" fill="#7fa6c2"/>'
              f'<path d="M{x} {y}h{n(w * .24)}q{n(-w * .03)} {n(h * .5)} {n(-w * .24)} {n(h * .7)}ZM{x + w} {y}h{n(-w * .24)}q{n(w * .03)} {n(h * .5)} {n(w * .24)} {n(h * .7)}Z" fill="#f4f8fa" opacity=".75"/>'
              f'<path d="M{n(x + w * .2)} {n(y + h * .85)}L{n(x + w * .7)} {n(y + h * .15)}" stroke="#ffffff" stroke-width="4" opacity=".35"/>')
    bars = "".join(f"M{n(x + w * i / nx)} {y}v{h}" for i in range(1, nx)) + "".join(f"M{x} {n(y + h * i / ny)}h{w}" for i in range(1, ny))
    return s + f'<path d="{bars}" stroke="{frame}" stroke-width="2.4"/><path d="M{x} {y + 1.5}h{w}" stroke="#000000" stroke-width="3" opacity=".18"/>'


def shutter(x, y, w, h, c, d, heart=False) -> str:
    planks = "".join(f"M{x + i * 6 + 6} {y}v{h}" for i in range(w // 6))
    s = f'<path d="{rect(x, y, w, h)}" fill="{c}"/><path d="{planks}" stroke="{d}" stroke-width="1"/><path d="M{x} {n(y + h * .16)}h{w}M{x} {n(y + h * .84)}h{w}" stroke="{d}" stroke-width="4"/>'
    if heart:
        return s + f'<path d="M{n(x + w / 2)} {n(y + h * .42 + 5)}l-5 -6q0 -5 5 -2q5 -3 5 2z" fill="{d}"/>'
    return s + f'<path d="M{x + 2} {n(y + h * .82)}L{x + w - 2} {n(y + h * .2)}" stroke="{d}" stroke-width="3"/>'


# ----------------------------------------------------------------------------- the houses
def chalet(on: bool) -> str:
    """Stone base, log walls, carved balcony, shutters with hearts, deep snow on the roof. Foot at y = 0."""
    u, r = "hc", Rng(23)
    gable = "M-196 -52V-236L0 -356L196 -236V-52Z"
    rows = range(-344, -52, 13)
    grain = "".join(f"M{n(-190 + r() * 380)} {n(-330 + r() * 270)}h{n(8 + r() * 26)}" for _ in range(70))
    ends = [-228 + k * 13 for k in range(14)]
    b = -150
    balcony = (f'<path d="{rect(-206, b - 34, 412, 44)}" fill="#5b3a22"/><path d="M-206 {b + 1.5}H206" stroke="#a06b3e" stroke-width="2"/><path d="{"".join(f"M{-200 + k * 49} {b + 10}h12l-3 12h-6Z" for k in range(9))}" fill="#4a2e1a"/>'
               f'<path d="{rect(-204, b - 34, 408, 6)}" fill="#8d5a32"/>'
               + "".join(f'<path d="{"".join(rect(-201 + k * 14.6, b - 28, 12, 28) for k in range(i, 28, 2))}" fill="{c}"/>' for i, c in enumerate(("#a87244", "#9a6538")))
               + f'<path d="{"".join(f"M{n(-195 + k * 14.6)} {b - 10}l-3 -4q0 -4 3 -2q3 -2 3 2Z" for k in range(28))}" fill="#4a2e1a"/><path d="M-206 {b - 35}q26 -7 60 -4t80 0t84 -1t90 1t98 4v2H-206Z" fill="#ffffff"/>')

    def box(x, w):
        ks = [x + 3 + k * 7 for k in range(w // 7)]
        twig = lambda v: f"M{v} {b - 42}q-5 -9 -8 -7M{v} {b - 42}q1 -10 4 -11M{v} {b - 42}q-1 9 -4 12"  # noqa: E731
        return (f'<path d="{rect(x, b - 44, w, 12)}" fill="#5b3a22"/>' + "".join(f'<path d="{"".join(twig(v) for v in ks[i::2])}" stroke="{c}" stroke-width="2.6" stroke-linecap="round" fill="none"/>' for i, c in enumerate(("#3f8456", "#2f6b45")))
                + f'<path d="{"".join(oval(v, b - 44, 2.6, 2.6) for v in ks[1::2])}" fill="#d23b3b"/><path d="M{x - 2} {b - 49}q{n(w / 4)} -7 {n(w / 2)} -3t{n(w / 2 + 4)} 1q-6 4 -14 3t-20 1t-20 -1t-20 1Z" fill="#ffffff"/>')

    def win(x, y, w, h, sh=20):
        return (shutter(x - sh - 5, y - 3, sh, h + 6, "#b8433a", "#7d231f", True) + shutter(x + w + 5, y - 3, sh, h + 6, "#b8433a", "#7d231f", True)
                + f'<path d="{rect(x - 7, y - 8, w + 14, 6)}" fill="#5b3a22"/>' + window(x, y, w, h, on, "#f3e6cf")
                + f'<path d="{rect(x - 7, y + h + 3, w + 14, 5)}" fill="#5b3a22"/><path d="M{x - 7} {y + h + 3}q{n((w + 4) * .3)} -7 {n((w + 4) * .55)} -5t{n((w + 4) * .45 + 10)} 4v4H{x - 7}Z" fill="#ffffff"/>')

    fringe, ice = [], []
    for k in range(15):
        t = (k + .6) / 15
        for q in (1, -1):
            x, y = q * t * 272, -341 + t * 162
            fringe.append(f"M{n(x - 9)} {n(y - q * 5.8)}Q{n(x)} {n(y + 12)} {n(x + 9)} {n(y + q * 5.8)}Z")
    for d, k in ((8, 20), (20, 12), (31, 25), (43, 10), (56, 17), (72, 9)):
        ice += [f"M{x - 2.8} {n(-184 - d * .6)}l2.8 {k}l2.8 {-k}Z" for x in (-286 + d, 286 - d)]
    roof = ('<path d="M-286 -196L0 -372L286 -196L273 -179L0 -341L-273 -179Z" fill="url(#hcr)"/><path d="M-279 -188L0 -358L279 -188" stroke="#3f2816" stroke-width="1.5" fill="none"/>'
        '<path d="M-276 -183L0 -350L276 -183" stroke="#a06b3e" stroke-width="1.4" fill="none"/>'
            f'<path d="{"".join(fringe)}" fill="#5b3a22"/><path d="M0 -356l11 14l-11 20l-11 -20Z" fill="#6b4226" stroke="#a06b3e" stroke-width="1.5"/><circle cx="0" cy="-340" r="3.2" fill="#f3e3c2"/>')
    drift = ('<path d="M-294 -191Q-297 -212 -272 -223L-24 -389Q0 -402 24 -389L272 -223Q297 -212 294 -191Q283 -185 272 -198L0 -366L-272 -198Q-283 -185 -294 -191Z" fill="url(#hcsn)"/>'
             '<path d="M-292 -192Q-283 -188 -272 -200L0 -368L272 -200Q283 -188 292 -192" stroke="#b9cfe6" stroke-width="4.5" fill="none"/>'
                 '<path d="M-220 -234Q-150 -282 -70 -324M60 -332Q130 -292 190 -258" stroke="#dbe8f4" stroke-width="3" fill="none" stroke-linecap="round"/>'
             f'<path d="{"".join(ice)}" fill="#dcedfa" stroke="#a9c8e4" stroke-width=".7"/>')
    chimney = (stones(112, -418, 48, 130, 9, ["#a59c93", "#b5ada4", "#8f867d", "#bdb3a6"], 16, 10, "#756d65")
               + '<path d="M105 -427h62v10h-62z" fill="#8f867d"/><path d="M102 -426Q102 -441 118 -441H154Q170 -441 170 -426Z" fill="#ffffff"/><path d="M104 -427H168" stroke="#b9cfe6" stroke-width="3"/>')
    door = ('<path d="M-31 -100h62v100h-62z" fill="#5b3a22"/><path d="M-25 0V-80Q0 -104 25 -80V0Z" fill="#7d4b2a"/><path d="M-13 0V-90M0 0V-93M13 0V-90" stroke="#5b3320" stroke-width="1.6"/>'
        '<path d="M-25 -20H25M-25 -62H25" stroke="#2b2622" stroke-width="3"/>'
            + window(-11, -76, 22, 22, on, "#5b3320", 2, 2)
            + '<circle cx="18" cy="-42" r="3" fill="#e6c25a"/><circle cx="0" cy="-42" r="9" fill="none" stroke="#2f6b45" stroke-width="5"/><path d="M-4 -34l4 -4l4 4l-1 6l-3 -4l-3 4Z" fill="#d23b3b"/>')
    logs = Ink()
    for a in range(6):
        for c in range(5):
            logs.add(["#d9ae7c", "#c99762", "#e2bb8c"][(a + c * 2) % 3], oval(-259 + c * 11.5 + a % 2 * 2.5, -6 - a * 10.3, 5.4, 5.4))
    pile = ('<path d="M-274 -66H-198L-194 -76H-278Z" fill="#6b4226"/><path d="M-280 -75Q-276 -89 -262 -88H-208Q-192 -86 -191 -75Z" fill="#ffffff"/><path d="M-268 -66V0M-204 -66V0" stroke="#7a4c29" stroke-width="4"/>'
            + logs.fill(' stroke="#7a4c29" stroke-width="1.3"'))
    skis = ('<path d="M168 0L178 -104Q181 -112 185 -105L175 0ZM182 0L195 -103Q199 -110 202 -102L189 0Z" fill="#2f7fc0"/><path d="M172 -46h7M185 -46h8" stroke="#1c1f24" stroke-width="7"/>'
        '<path d="M170 -20h7M184 -20h7" stroke="#ffd166" stroke-width="3"/>'
            f'<path d="M210 0L216 -88M220 0L223 -88{oval(210.5, -7, 4.5, 4.5)}{oval(220, -7, 4.5, 4.5)}" stroke="#59616c" stroke-width="2" fill="none"/>')
    ground = ('<path d="M-40 0h80l8 9H-48Z" fill="#a39b91"/><path d="M-50 9h100l8 9H-58Z" fill="#8f877d"/><path d="M-42 0h84v3H-42ZM-52 9h104v3H-52Z" fill="#ffffff"/>'
              + (spill(-26, 52, 16, 62, u) + spill(-146, 54, 2, 46, u) + spill(88, 54, 2, 46, u) if on else "")
              + '<path d="M-300 8Q-250 -14 -200 2Q-120 -10 -60 6L-56 22H-300ZM60 8Q120 -12 190 0Q250 -14 312 8V22H56Z" fill="url(#hcsn)"/>')
    return (f'<defs>{vert("hcr", "#8d5a32", "#5b3a22")}{vert("hcsn", "#ffffff", "#e4edf6")}{vert("hcw", "#8f5a31", "#b57d4a")}{spill_def(u)}<clipPath id="hcg"><path d="{gable}"/></clipPath></defs>'
            f'<path d="M-300 4Q-200 -10 0 -6T310 4Q200 16 0 14T-300 4Z" fill="#a9bfd8" opacity=".55"/>{chimney}<path d="{gable}" fill="url(#hcw)"/>'
                f'<g clip-path="url(#hcg)"><path d="{"".join(f"M-200 {y}H200" for y in rows)}" stroke="#6f4322" stroke-width="2"/>'
            f'<path d="{"".join(f"M-200 {y + 3}H200" for y in rows)}" stroke="#cf9760" stroke-width="1.6" opacity=".55"/><path d="{grain}" stroke="#7d4e29" stroke-width="1.2" opacity=".6"/>'
                f'<path d="M-290 -180L0 -354L290 -180V-150L0 -318L-290 -150Z" fill="#2b1608" opacity=".34"/></g>'
            + "".join(f'<path d="{"".join(oval(x, y, 7, 6) for y in ends)}" fill="{c}" stroke="#6f4322" stroke-width="1.6"/>' for x, c in ((-198, "#c98f58"), (198, "#b57b46")))
            + stones(-202, -54, 404, 54, 17, GRANITE[:5], 25, 13, "#7d766d") + '<path d="M-202 -54H202" stroke="#5b3a22" stroke-width="7"/><path d="M-196 -140H196V-120H-196Z" fill="#2b1608" opacity=".3"/>'
            f'<circle cx="0" cy="-296" r="17" fill="#5b3a22"/><circle cx="0" cy="-296" r="12.5" fill="{"#ffe08a" if on else "#a9cbe2"}"/><path d="M-12 -296H12M0 -308V-284" stroke="#5b3a22" stroke-width="2.5"/>'
            + win(-122, -240, 42, 48) + win(80, -240, 42, 48) + '<path d="M-29 -252h58v102h-58z" fill="#5b3a22"/>' + window(-24, -246, 21, 96, on, "#f3e6cf", 1, 4) + window(3, -246, 21, 96, on, "#f3e6cf", 1, 4)
            + win(-142, -116, 50, 46) + win(92, -116, 50, 46) + door + balcony + box(-150, 84) + box(66, 84) + roof + drift + lantern(-46, -92, on) + lantern(56, -92, on) + pile + skis + ground)


def longhouse(on: bool) -> str:
    """A Breton longhouse: granite, slates, dormers, hydrangeas. 680 wide, foot at y = 351."""
    u, r, G, eave, ridge = "ho", Rng(41), 351, 221, 62
    slates, y, row = Ink(), ridge + 9, 0
    while y < eave - 2:
        t = (y - ridge) / (eave - ridge)
        a = 62 + (1 - t) * 26 - 26
        b = 680 - a
        x = a + (6.5 if row % 2 else 0)
        while x < b - 3:
            slates.add(r.pick(["#4b5a6b", "#54647a", "#445162", "#5d6c80", "#4f5f6c"]), rect(x, y - 8, min(12.4, b - x), 7.4))
            x += 13
        y += 9
        row += 1

    def dormer(x):
        e = eave
        return (f'<path d="M{x - 24} {e - 26}V{e - 78}L{x} {e - 104}L{x + 24} {e - 78}V{e - 26}Z" fill="#f6f2e8"/>' + stones(x - 24, e - 80, 7, 54, x, GRANITE[:5], 7, 9) + stones(x + 17, e - 80, 7, 54, x + 3, GRANITE[:5], 7, 9)
                + f'<path d="M{x - 33} {e - 70}L{x} {e - 107}L{x + 33} {e - 70}" stroke="#37434f" stroke-width="7" fill="none" stroke-linejoin="round"/>'
                    f'<path d="M{x - 32} {e - 74}L{x} {e - 110}L{x + 32} {e - 74}" stroke="#66768a" stroke-width="1.5" fill="none"/>'
                f'<path d="{rect(x - 14, e - 72, 28, 40)}" fill="#2f73b0"/><path d="{rect(x - 11, e - 69, 22, 34)}" fill="{"#ffe08a" if on else "#cfe6f5"}"/>'
                    f'<path d="M{x} {e - 69}V{e - 35}M{x - 11} {e - 58}H{x + 11}M{x - 11} {e - 47}H{x + 11}" stroke="#2f73b0" stroke-width="2"/><path d="{rect(x - 17, e - 33, 34, 5)}" fill="#c6bfb3"/>')

    def chimney(x):
        return (stones(x, 26, 38, 60, x + 9, GRANITE[:5], 15, 9) + f'<path d="{rect(x - 4, 20, 46, 8)}" fill="#8a837a"/><path d="M{x + 6} 20V9H{x + 14}V20ZM{x + 23} 20V9H{x + 31}V20Z" fill="#b96a45"/>'
            f'<path d="M{x + 4} 9H{x + 16}M{x + 21} 9H{x + 33}" stroke="#96502f" stroke-width="2.5"/>')

    quoins = Ink()
    for x, right in ((82, False), (598, True)):
        for k in range((G - 214) // 14):
            w = 20 if k % 2 else 13
            quoins.add(r.pick(GRANITE[:5]), rect(x - w if right else x, 223 + k * 14, w, 13))
    yw = G - 92

    def win(x):
        return (f'<path d="M{x - 9} {yw - 16}h64v12h-64ZM{x - 8} {yw + 64}h62v7h-62Z" fill="#c9c1b4" stroke="#8a837a" stroke-width="1"/>' + shutter(x - 29, yw - 3, 23, 66, "#3b7ea8", "#235b80") + shutter(x + 52, yw - 3, 23, 66, "#3b7ea8", "#235b80")
                + window(x, yw, 46, 60, on))

    door = (f'<path d="M306 {G}V{G - 94}Q340 {G - 122} 374 {G - 94}V{G}Z" fill="#c9c1b4" stroke="#8a837a"/><path d="M314 {G}V{G - 90}Q340 {G - 111} 366 {G - 90}V{G}Z" fill="#2f73a4"/>'
        f'<path d="M327 {G}V{G - 96}M340 {G}V{G - 100}M353 {G}V{G - 96}" stroke="#1d5179" stroke-width="1.6"/>'
            + window(326, G - 84, 28, 26, on, "#2f73a4", 2, 2) + f'<circle cx="358" cy="{G - 42}" r="3" fill="#e6c25a"/><path d="M302 {G}h76v7h-76z" fill="#b7aea1"/>')
    f1, f2, f3 = ["#e58ab4", "#f0a9c8", "#6f8fd8"], ["#6f8fd8", "#8aa4e6", "#a98bd6", "#c49be0"], ["#a98bd6", "#c49be0", "#e58ab4"]
    return (f'<defs>{spill_def(u)}</defs>{chimney(74)}{chimney(568)}{smoke(100, 2, on)}<path d="M62 {ridge}H618L650 {eave}H30Z" fill="#37434f"/>{slates.fill()}<path d="M58 63H622" stroke="#a9b4c0" stroke-width="6" '
        f'stroke-linecap="round"/>{dormer(178)}{dormer(340)}{dormer(502)}'
            + stones(82, 222, 516, G - 222, 31, GRANITE, 27, 13, "#8f887e") + '<path d="M82 226H598v14H82Z" fill="#1c2430" opacity=".28"/>' + win(130) + win(224) + win(410) + win(504) + door
            + f'<path d="M26 219H654V226H26Z" fill="#8e9aa7"/><path d="M26 220H654" stroke="#c6d0da" stroke-width="1.5"/>'
                f'<path d="M603 226V{G}" stroke="#8e9aa7" stroke-width="5"/>' + quoins.fill(' stroke="#8a837a" stroke-width=".7"') + lantern(74, 276, on)
            + flowers(18, G + 3, 66, 46, 21, f2) + flowers(604, G + 3, 60, 42, 33, [*f1, "#a98bd6"]) + flowers(112, G + 3, 62, 30, 61, f1) + flowers(214, G + 3, 70, 32, 71, f2) + flowers(400, G + 3, 64, 30, 81, f3) + flowers(506, G
                + 3, 66, 34, 91, f2)
            + (spill(316, 48, G + 6, 56, u) + spill(130, 46, G + 4, 36, u) + spill(504, 46, G + 4, 36, u) if on else ""))


TOWER, FOOT, HEAD = 850, 96, 57  # the lighthouse: height of the shaft, half-widths at its foot and at its head
LAMP = 957  # height of the lamp


def lighthouse(on: bool) -> str:
    """A tall lighthouse of painted granite: coursed blocks that turn with the tower, a gallery on corbels,
    a Fresnel lens behind diamond panes, a ribbed dome. Lit from the right, where the sun is. Foot at y = 0."""
    u, r = "hl", Rng(57)
    white, red, iron, dressed, joint = "#ffffff" if on else "#f3f0e8", "#f0403a" if on else "#c13a36", "#2b313c", "#c9c1b4", "#8a837a"

    def half(h):
        return HEAD + (FOOT - HEAD) * (1 - h / TOWER) ** 1.7

    def at(s, h):  # a point of the shaft: s from -1 (left edge) to 1 (right edge); the courses arch above the eye
        return f"{n(half(h) * s)} {n(-h - h / TOWER * 11 * (1 - s * s))}"

    def course(h, back=False):
        a = half(h) * (-1 if back else 1)
        return f"Q0 {n(-h - h / TOWER * 22)} {n(a)} {n(-h)}"

    def ring(h0, h1):
        hs = [h0 + (h1 - h0) * k / 5 for k in range(1, 5)]
        return (f"M{n(-half(h0))} {n(-h0)}" + "".join(f"L{n(-half(h))} {n(-h)}" for h in [*hs, h1]) + course(h1)
                + "".join(f"L{n(half(h))} {n(-h)}" for h in [*hs[::-1], h0]) + course(h0, True) + "Z")

    bands = [(40 + k * 116, min(TOWER, 156 + k * 116)) for k in range(7)]
    paint = "".join(f'<path d="{"".join(ring(a, b) for a, b in bands[i::2])}" fill="{c}"/>' for i, c in enumerate((white, red)))
    rows, ups, dull, pale = [], [], [], []
    for k, h in enumerate(range(54, TOWER, 14)):
        rows.append(f"M{n(-half(h))} {n(-h)}{course(h)}")
        turns = [math.radians(-84 + 24 * i + (12 if k % 2 else 0)) for i in range(8)]
        for t0, t1 in zip(turns, turns[1:], strict=False):
            s0, s1 = math.sin(t0), math.sin(min(t1, math.pi / 2))
            if h + 14 < TOWER:
                ups.append(f"M{at(s0, h)}L{at(s0, h + 14)}")
                v = r()
                if v < .3:
                    (dull if v < .17 else pale).append(f"M{at(s0, h)}L{at(s1, h)}L{at(s1, h + 14)}L{at(s0, h + 14)}Z")
    masonry = (f'<path d="{"".join(dull)}" fill="#5a4a3a" opacity=".1"/><path d="{"".join(pale)}" fill="#ffffff" opacity=".13"/>'
               f'<path d="{"".join(rows)}{"".join(ups)}" stroke="#3a2a22" stroke-width="1.3" fill="none" opacity=".2"/>')

    def streak(s, h, w, length):  # rain drags rust and salt down the paint
        x, y = half(h) * s, -h
        return f"M{n(x - w)} {n(y)}H{n(x + w)}L{n(x + w * .3 + s * 4)} {n(y + length)}L{n(x - w * .2 + s * 4)} {n(y + length * .8)}Z"

    openings = ((-.12, 214), (.3, 368), (-.3, 522), (.12, 676))
    rust = "".join(streak(-.9 + r() * 1.8, TOWER - 6, 2 + r() * 3, 40 + r() * 110) for _ in range(13)) + "".join(streak(s + d, h - 6, 2.5, 46 + r() * 30) for s, h in openings for d in (-.13, .13))
    light = (f'<path d="{ring(40, TOWER)}" fill="url(#{u}damp)"/><path d="{rust}" fill="#6a4a30" opacity=".17"/><path d="{ring(40, TOWER)}" fill="url(#{u}turn)"/>')

    def opening(s, h):
        x, y = half(h) * s, -h
        w = 11 * math.sqrt(1 - s * s)
        return (f'<path d="M{n(x - w - 6)} {n(y + 4)}V{n(y - 32)}Q{n(x)} {n(y - 52)} {n(x + w + 6)} {n(y - 32)}V{n(y + 4)}Z" fill="{dressed}" stroke="{joint}" stroke-width="1.2"/>'
                f'<path d="M{n(x - w)} {n(y)}V{n(y - 30)}Q{n(x)} {n(y - 45)} {n(x + w)} {n(y - 30)}V{n(y)}Z" fill="{"#ffe08a" if on else "#6f93ad"}"/>'
                + ("" if on else f'<path d="M{n(x - w)} {n(y)}V{n(y - 30)}Q{n(x)} {n(y - 45)} {n(x + w)} {n(y - 30)}v6Q{n(x)} {n(y - 38)} {n(x - w + 5)} {n(y - 24)}V{n(y)}Z" fill="#1c2430" opacity=".45"/>')
                + f'<path d="M{n(x)} {n(y)}v-38M{n(x - w)} {n(y - 14)}h{n(2 * w)}M{n(x - w)} {n(y - 27)}h{n(2 * w)}" stroke="#f6f2e8" stroke-width="1.8"/>'
                f'<path d="{rect(x - w - 9, y + 2, 2 * w + 18, 6)}" fill="{dressed}" stroke="{joint}" stroke-width="1"/>')

    # the foot: a granite plinth, steps, an arched door in dressed stone
    voussoirs = "".join(f"M{n(26 * math.cos(t))} {n(-86 - 26 * math.sin(t))}L{n(39 * math.cos(t))} {n(-86 - 39 * math.sin(t))}" for t in (math.pi * k / 7 for k in range(8)))
    foot = (stones(-116, -40, 232, 46, 91, GRANITE, 27, 13, "#8f887e") + f'<path d="{rect(-116, -40, 232, 46)}" fill="url(#{u}turn)"/><path d="{rect(-121, -47, 242, 9)}" fill="{dressed}" stroke="{joint}" stroke-width="1"/>'
            f'<path d="M-39 -8V-86A39 39 0 0 1 39 -86V-8Z" fill="{dressed}" stroke="{joint}" stroke-width="1.4"/><path d="{voussoirs}M-39 -66h13M26 -66h13M-39 -46h13M26 -46h13M-39 -26h13M26 -26h13" stroke="{joint}" stroke-width="1.4"/>'
            f'<path d="M-26 -8V-86A26 26 0 0 1 26 -86V-8Z" fill="#2f73a4"/><path d="M-13 -8V-108M0 -8V-112M13 -8V-108" stroke="#1d5179" stroke-width="1.6"/>'
            f'<path d="M-26 -8V-86A26 26 0 0 1 26 -86v6A26 26 0 0 0 -20 -80V-8Z" fill="#0b1a28" opacity=".35"/><path d="M-22 -72h26M-22 -28h26" stroke="{iron}" stroke-width="3"/><circle cx="17" cy="-46" r="3" fill="#e6c25a"/>'
            f'<path d="M-46 -8H46V0H-46ZM-56 0H56V8H-56Z" fill="#b7aea1" stroke="{joint}" stroke-width="1"/>')

    # the head: a moulded cornice on corbels, the gallery and its railing, the watch room
    T = -TOWER
    corbels = "".join(f"M{n(74 * math.sin(t) - 6 * math.cos(t))} {T - 16}h{n(12 * math.cos(t))}v14q{n(-6 * math.cos(t))} 10 {n(-12 * math.cos(t))} 16Z" for t in (math.radians(-56 + 16 * k) for k in range(8)))
    posts = [88 * math.sin(math.radians(-90 + 15 * k)) for k in range(13)]
    bars = [88 * math.sin(math.radians(-90 + 5 * k)) for k in range(37)]
    gallery = (f'<path d="M-60 {T + 10}H60L82 {T - 16}H-82Z" fill="#b0a08e"/><path d="M-60 {T + 10}H60L82 {T - 16}H-82Z" fill="#1c2430" opacity=".4"/><path d="{corbels}" fill="{dressed}" stroke="{joint}" stroke-width="1"/>'
               f'<path d="{rect(-62, T + 6, 124, 8)}" fill="{dressed}" stroke="{joint}" stroke-width="1"/><path d="M-90 {T - 26}H90L86 {T - 14}H-86Z" fill="{dressed}" stroke="{joint}" stroke-width="1"/>'
               f'<path d="{rect(-95, T - 33, 190, 8)}" fill="#d0c8ba" stroke="{joint}" stroke-width="1"/>'
               f'<path d="M-90 {T - 26}H90L86 {T - 14}H-86Z" fill="url(#{u}turn)"/>')
    room = (f'<path d="{rect(-52, T - 76, 104, 44)}" fill="{white}"/><path d="M-52 {T - 47}H52M-52 {T - 61}H52" stroke="#3a2a22" stroke-width="1.2" opacity=".2"/><path d="{rect(16, T - 70, 20, 37)}" fill="#2f73a4"/>'
            f'<path d="{rect(-52, T - 76, 104, 44)}" fill="url(#{u}turn)"/><path d="{rect(-60, T - 82, 120, 8)}" fill="{red}"/><path d="{rect(-60, T - 76, 120, 2.5)}" fill="#000000" opacity=".25"/>')
    railing = (f'<path d="{"".join(f"M{n(x)} {T - 33}v-30" for x in bars)}" stroke="{iron}" stroke-width=".9" opacity=".75"/><path d="{"".join(f"M{n(x)} {T - 33}v-34" for x in posts)}" stroke="{iron}" stroke-width="2.4"/>'
               f'<path d="M-89 {T - 65}H89" stroke="{iron}" stroke-width="3.4" stroke-linecap="round"/><path d="M-88 {T - 41}H88" stroke="{iron}" stroke-width="1.6"/>')

    # the lantern: a Fresnel lens behind diamond panes
    b, c = T - 82, T - 144
    lens = "".join(f'<path d="{oval(0, -LAMP, 21 - 4.6 * k, 25 - 5.4 * k)}" fill="{q}"/>' for k, q in enumerate(("#ffd94a", "#ffe08a", "#ffe9a6", "#fff0a0") if on else ("#9fb9bd", "#c9dcd8", "#a9c6c6", "#f3e6b4")))
    prisms = "".join(f"M{n(-w)} {n(-LAMP + d)}h{n(2 * w)}" for d, w in ((-28, 13), (-24, 16), (-20, 18), (22, 17)))
    net = "".join(f"M{x} {b}L{x + 32} {c}M{x + 32} {b}L{x} {c}" for x in (-48, -16, 16))
    lantern_room = (f'<path d="{rect(-48, c, 96, b - c)}" fill="{"#ffe39a" if on else "#cfe3ee"}"/><path d="M-10 {b}v-8h20v8z" fill="{iron}"/>{lens}<path d="{prisms}" stroke="{"#ffb44a" if on else "#7f9da6"}" stroke-width="2"/>'
                    + ("" if on else f'<path d="M20 {b}L44 {c}H48V{b}Z" fill="#ffffff" opacity=".55"/><path d="M-48 {c}H-34L-44 {b}H-48Z" fill="#5a7890" opacity=".35"/>')
                    + f'<path d="{net}" stroke="{iron}" stroke-width="1.7"/><path d="M-48 {b}V{c}M-16 {b}V{c}M16 {b}V{c}M48 {b}V{c}" stroke="{iron}" stroke-width="3"/><path d="{rect(-52, b - 4, 104, 6)}" fill="{iron}"/>')
    ribs = "".join(f"M{x} {c - 8}C{n(x * .95)} {c - 34} {n(x * .55)} {c - 52} {n(x * .16)} {c - 58}" for x in (-50, -32, -11, 11, 32, 50))
    dome = (f'<path d="M-54 {c - 8}C-52 {c - 38} -30 {c - 56} -9 {c - 59}H9C30 {c - 56} 52 {c - 38} 54 {c - 8}Z" fill="{red}"/><path d="M-54 {c - 8}C-52 {c - 38} -30 {c - 56} -9 {c - 59}H9C30 {c - 56} 52 {c - 38} 54 {c - 8}Z" fill="url(#{u}turn)"/>'
            f'<path d="{ribs}" stroke="#7d211f" stroke-width="1.8" fill="none"/><path d="M24 {c - 45}Q38 {c - 34} 42 {c - 16}" stroke="#ffffff" stroke-width="4" stroke-linecap="round" fill="none" opacity=".4"/>'
            f'<path d="{rect(-59, c - 9, 118, 9)}" fill="#7d211f"/><path d="M-58 {c - 8}H58" stroke="#e58a80" stroke-width="1.2"/><path d="M-9 {c - 58}v-9h18v9z" fill="{iron}"/>'
            f'<path d="{oval(0, c - 75, 11, 10)}" fill="#7d211f"/><path d="{oval(3, c - 78, 4, 3)}" fill="#e58a80"/>'
            f'<path d="M0 {c - 84}V{c - 132}M-15 {c - 106}H15" stroke="{iron}" stroke-width="2.4"/><path d="M-22 {c - 106}l9 -5v10zM14 {c - 113}l13 7l-13 7z" fill="{iron}"/>')
    defs = (f'<linearGradient id="{u}turn"><stop offset="0" stop-color="#101a2c" stop-opacity=".46"/><stop offset=".22" stop-color="#101a2c" stop-opacity=".3"/><stop offset=".6" stop-color="#101a2c" stop-opacity=".03"/>'
            f'<stop offset=".78" stop-color="#ffffff" stop-opacity=".14"/><stop offset="1" stop-color="#101a2c" stop-opacity=".16"/></linearGradient>'
            f'<linearGradient id="{u}damp" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#5f6a4a" stop-opacity=".5"/>'
            f'<stop offset=".13" stop-color="#6a6a50" stop-opacity=".14"/><stop offset=".3" stop-color="#6a6a50" stop-opacity="0"/></linearGradient>')
    return (f'<defs>{defs}</defs>{paint}{masonry}{light}' + "".join(opening(s, h) for s, h in openings) + foot + gallery + room + lantern_room + dome + railing)


def keeper(on: bool) -> str:
    """The keeper's cottage: whitewashed walls between granite quoins, a slate roof. 220 wide, foot at y = 0."""
    r, slates, quoins = Rng(83), Ink(), Ink()
    eave, ridge = -112, -204
    for k in range(10):
        y, inset = ridge + 6 + k * 9, (9 - k) * 2.2
        left, right = -118 + inset, 118 - inset
        for j in range(20):
            x = left + j * 13 - (6.5 if k % 2 else 0)
            a, z = max(left, x), min(right, x + 12.4)
            if z - a > 2:
                slates.add(r.pick(["#4b5a6b", "#54647a", "#445162", "#5d6c80", "#4f5f6c"]), rect(a, y, z - a, 7.4))
    for k in range(8):
        w = 20 if k % 2 else 13
        for x in (-104, 104 - w):
            quoins.add(r.pick(GRANITE[:5]), rect(x, -112 + k * 14, w, 13))
    wash = "".join(f"M{n(-82 + r() * 160)} {n(-96 + r() * 80)}h{n(6 + r() * 16)}" for _ in range(26))  # the stones show through the limewash
    stack = (stones(-92, -246, 32, 52, 19, GRANITE[:5], 15, 9) + '<path d="M-96 -252h40v8h-40z" fill="#8a837a"/><path d="M-84 -252v-12h9v12zM-74 -252v-12h9v12z" fill="#b96a45"/>' + smoke(-74, -272, on))
    door = ('<path d="M-27 0V-84H27V0Z" fill="#c9c1b4" stroke="#8a837a"/><path d="M-19 0V-77H19V0Z" fill="#2f73a4"/><path d="M-9.5 0V-77M0 0V-77M9.5 0V-77" stroke="#1d5179" stroke-width="1.5"/>'
            + window(-12, -70, 24, 22, on, "#2f73a4", 2, 2) + '<circle cx="13" cy="-34" r="2.6" fill="#e6c25a"/><path d="M-32 -1h64v7h-64z" fill="#b7aea1"/>')
    opening = ('<path d="M36 -88h44v10h-44ZM37 -29h42v6h-42Z" fill="#c9c1b4" stroke="#8a837a" stroke-width="1"/>' + shutter(28, -78, 12, 49, "#b5443f", "#7d2a28") + shutter(76, -78, 12, 49, "#b5443f", "#7d2a28") + window(43, -75, 30, 43, on))
    small = '<path d="M-78 -82h36v8h-36ZM-77 -38h34v6h-34Z" fill="#c9c1b4" stroke="#8a837a" stroke-width="1"/>' + window(-72, -72, 24, 31, on, nx=2, ny=2)
    return (f'{stack}<path d="M-98 {ridge}H98L122 {eave + 2}H-122Z" fill="#37434f"/>{slates.fill()}<path d="M-100 {ridge}H100" stroke="#a9b4c0" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="{rect(-104, eave, 208, 112)}" fill="#efeae0"/><path d="{wash}" stroke="#b9ae9c" stroke-width="2.4" opacity=".55"/><path d="{rect(-104, -14, 208, 14)}" fill="#7a7a62" opacity=".28"/>'
            f'<path d="{rect(-104, eave, 208, 13)}" fill="#1c2430" opacity=".28"/><path d="{rect(-104, eave, 30, 112)}" fill="#1c2430" opacity=".08"/>' + quoins.fill(' stroke="#8a837a" stroke-width=".7"')
            + small + opening + door + f'<path d="{rect(-124, eave - 2, 248, 7)}" fill="#8e9aa7"/><path d="M-124 {eave - 1}H124" stroke="#c6d0da" stroke-width="1.5"/><path d="M99 {eave + 4}V0" stroke="#8e9aa7" stroke-width="4"/>'
            + lantern(-30, -62, on) + flowers(-104, 3, 62, 30, 25, ["#6f8fd8", "#8aa4e6", "#a98bd6"]) + flowers(38, 3, 56, 24, 37, ["#e58ab4", "#f0a9c8", "#c49be0"]))


def farmhouse(on: bool) -> str:
    """A stone farmhouse seen from its gable: canal tiles, wisteria, lavender. 680 wide, foot at y = 333."""
    u, r, G, top, ap, ey = "hm", Rng(77), 333, 196, 62, 208
    st = ["#d8c49d", "#c9b288", "#e3d2ae", "#bfa67c", "#d1b98f", "#ead9b6"]
    tiles, shine = Ink(), []
    for k in range(40):
        x = 40 + (k + .5) / 40 * 600
        y, a = ap + abs(x - 340) / 300 * (ey - ap), math.atan2(ey - ap, 300) * (-1 if x < 340 else 1)
        c, s = math.cos(a), math.sin(a)
        p = lambda px, py, c=c, s=s, x=x, y=y: f"{n(x + px * c - py * s)} {n(y + px * s + py * c)}"  # noqa: E731
        tiles.add(r.pick(["#c9663f", "#d57a4e", "#b95733", "#de8a5c", "#c4704a"]), f"M{p(-9.5, 2)}Q{p(-9.5, -10)} {p(0, -10)}Q{p(9.5, -10)} {p(9.5, 2)}Z")
        shine.append(f"M{p(-6, -3)}Q{p(-5, -7.5)} {p(0, -7.5)}")

    def win(x, y, w, h, sh=22):
        return (f'<path d="M{x - 8} {y - 15}h{w + 16}v11h{-w - 16}ZM{x - 7} {y + h + 3}h{w + 14}v6h{-w - 14}Z" fill="#e9dcbd" stroke="#b39c72"/>' + shutter(x - sh - 6, y - 3, sh, h + 6, "#6f9a86", "#467563") + shutter(x + w
            + 6, y - 3, sh, h + 6, "#6f9a86", "#467563")
                + window(x, y, w, h, on, "#f6f0e2"))

    leaves, blooms = Ink(), Ink()
    for _ in range(44):
        y, x, t = top + 14 + r() * (G - top - 30), 80 + (r() - .35) * 26, (r() * 80 - 40) * math.pi / 180
        leaves.add(r.pick(["#5f9a4a", "#74ad5c", "#4c8440"]), f"M{n(x - 3 * math.cos(t))} {n(y - 3 * math.sin(t))}l{n(6 * math.cos(t))} {n(6 * math.sin(t))}")
    for k in range(8):
        y, x = top + 22 + k * 15, 74 + k % 3 * 11
        blooms.add("#a98bd6" if k % 2 else "#bfa6e4", f"M{x - 5} {y}Q{x} {y - 5} {x + 5} {y}Q{x + 4} {y + 12} {x} {y + 19}Q{x - 4} {y + 12} {x - 5} {y}Z")
    wisteria = (f'<path d="M84 {G}Q66 {G - 70} 82 {top + 22}" stroke="#6b4a30" stroke-width="5" fill="none"/>' + "".join(f'<path d="{"".join(p)}" stroke="{c}" stroke-width="7" stroke-linecap="round"/>' for c, p in leaves.d.items()) + blooms.fill())
    lav = []
    for x in (598, 620, 642):
        lav += [(n(x - 10 + k * 2.9), n(x - 14 + k * 4), G - 25 - k * 5 % 7) for k in range(8)]
    lavender = (f'<path d="{"".join(oval(x, G - 3, 13, 7) for x in (598, 620, 642))}" fill="#7c9a6a"/><path d="{"".join(f"M{a} {G - 4}L{b} {y}" for a, b, y in lav)}" stroke="#7c9a6a" stroke-width="1.2"/>'
        f'<path d="{"".join(f"M{b} {y - 6}v7" for _a, b, y in lav)}" stroke="#8a6cc6" stroke-width="3.8" stroke-linecap="round"/>')
    door = (f'<path d="M298 {G}V{G - 78}Q298 {G - 122} 340 {G - 122}T382 {G - 78}V{G}Z" fill="#e9dcbd" stroke="#b39c72"/><path d="M307 {G}V{G - 76}Q307 {G - 112} 340 {G - 112}T373 {G - 76}V{G}Z" fill="#5f8b77"/>'
        f'<path d="M340 {G}V{G - 112}M323 {G}V{G - 102}M357 {G}V{G - 102}" stroke="#3d6955" stroke-width="1.8"/>'
            + window(314, G - 88, 20, 30, on, "#5f8b77", 1, 2) + window(346, G - 88, 20, 30, on, "#5f8b77", 1, 2) + f'<circle cx="336" cy="{G - 44}" r="2.6" fill="#e6c25a"/><path d="M292 {G}h96v7h-96z" fill="#cdbb95"/>')
    pots = "".join(f'<path d="M{x - 9} {G - 18}h18l-3 20h-12Z" fill="#c4683f"/>' + flowers(x - 13, G - 16, 26, 20, s, c) for x, s, c in ((402, 41, ["#e0483c", "#f06a55"]), (424, 49, ["#ffd166", "#f7e08a"]), (46, 51, ["#e0483c", "#f06a55"])))
    return (f'<defs>{spill_def(u)}<clipPath id="hmf"><path d="M82 {G}V{top + 2}L340 70L598 {top + 2}V{G}Z"/></clipPath></defs>' + stones(186, 36, 42, 78, 5, st, 17, 10, "#b39c72")
            + f'<path d="M181 30h52v8h-52z" fill="#b95733"/><path d="M192 30V22H222V30" stroke="#b95733" stroke-width="4" fill="none"/>{smoke(210, 12, on)}<g clip-path="url(#hmf)">' + stones(82, 64, 516, G - 64, 37, st, 27, 13, "#b39c72")
            + f'<path d="M60 {top + 14}L340 72L620 {top + 14}V{top + 36}L340 96L60 {top + 36}Z" fill="#5a3a1c" opacity=".26"/></g><circle cx="340" cy="118" r="15" fill="#e9dcbd" stroke="#b39c72"/>'
                f'<circle cx="340" cy="118" r="10" fill="{"#ffe08a" if on else "#7fa6c2"}"/><path d="M330 118h20M340 108v20" stroke="#f6f0e2" stroke-width="2"/>'
            + win(320, 150, 40, 46) + win(180, G - 104, 46, 62) + win(452, G - 104, 46, 62) + door
            + f'<path d="M40 {ey + 2}L340 {ap + 4}L640 {ey + 2}L633 {ey + 12}L340 {ap + 18}L47 {ey + 12}Z" fill="#7a5230"/>{tiles.fill()}<path d="{"".join(shine)}" stroke="#f0b48a" stroke-width="1.5" fill="none"/>'
                f'<path d="M327 {ap + 3}Q327 {ap - 14} 340 {ap - 14}T353 {ap + 3}Z" fill="#de8a5c"/>'
            + wisteria + lantern(608, top + 66, on) + lavender + f'<path d="M246 {G - 20}h44M246 {G - 34}h44" stroke="#7a5230" stroke-width="5"/><path d="M251 {G}v-36M285 {G}v-36" stroke="#7a5230" stroke-width="4"/>' + pots
            + (spill(306, 68, G + 6, 60, u) + spill(180, 46, G + 2, 36, u) + spill(452, 46, G + 2, 36, u) if on else ""))


def farm(on: bool) -> str:
    """A farmyard: the house under its Virginia creeper, the barn open on the hay, a silo, a tractor. Foot at y = 0."""
    u, r = "hf", Rng(57)
    st, tl = ["#cdbb98", "#bfa984", "#d9c9a8", "#b39d78", "#c8b08a"], ["#a9512f", "#b9603a", "#984527", "#c46d44", "#8d4126"]
    dark_in = "#ffcf70" if on else "#33211a"

    def win(x):
        return (f'<path d="M{x - 7} -92h50v10h-50ZM{x - 6} -25h48v6h-48Z" fill="#e2d6ba" stroke="#a08a64"/>' + shutter(x - 24, -80, 18, 54, "#8c5a34", "#5f3a20") + shutter(x + 42, -80, 18, 54, "#8c5a34", "#5f3a20")
            + window(x, -78, 36, 50, on, "#f1e8d4"))

    def dormer(x):
        return (f'<path d="M{x - 20} -128V-168L{x} -188L{x + 20} -168V-128Z" fill="#d9c9a8"/><path d="M{x - 28} -160L{x} -191L{x + 28} -160" stroke="#8d4126" stroke-width="7" fill="none"/>' + window(x - 11, -164, 22, 30, on, "#f1e8d4", 2, 2))

    roof, y, row = Ink(), -118, 0
    while y > -228:
        t = max(0, (y + 222) / 114)
        a, b = -346 + 28 * (1 - t), -30 - 28 * (1 - t) + 28
        x = a - (7 if row % 2 else 0)
        while x < b:
            p, q = max(a, x), min(b, x + 13)
            if q - p > 3:
                roof.add(r.pick(tl), f"M{n(p)} {y}H{n(q)}v8q{n((p - q) / 2)} 5 {n(p - q)} 0Z")
            x += 14
        y -= 10
        row += 1
    house = (stones(-296, -262, 36, 70, 3, st, 15, 10, "#a08a64") + '<path d="M-301 -268h46v8h-46z" fill="#8d4126"/>' + smoke(-276, -282, on) + stones(-330, -112, 290, 112, 11, st, 25, 12, "#a08a64")
             + '<path d="M-330 -112H-40v14H-330Z" fill="#2b1608" opacity=".28"/><path d="M-346 -108L-318 -222H-30V-108Z" fill="#7a3820"/>' + roof.fill()
                 + '<path d="M-320 -222H-30" stroke="#d07a50" stroke-width="7" stroke-linecap="round"/><path d="M-346 -106H-30" stroke="#5f3a20" stroke-width="5"/>'
             + dormer(-250) + dormer(-140) + win(-302) + win(-122) + '<path d="M-212 0V-88h48V0Z" fill="#e2d6ba" stroke="#a08a64"/><path d="M-206 0V-82h36V0Z" fill="#8c5a34"/><path d="M-194 0V-82M-182 0V-82" stroke="#5f3a20" stroke-width="1.6"/>'
             + window(-200, -76, 24, 24, on, "#8c5a34", 2, 2) + '<circle cx="-176" cy="-38" r="2.6" fill="#e6c25a"/><path d="M-218 0h60v6h-60Z" fill="#b8a988"/>')
    vine = Ink()
    for _ in range(64):
        y = -r() * 116
        x = -328 + (r() - .4) * 26 + (r() * 30 if y < -90 else 0)
        vine.add(r.pick(["#b8301f", "#d1482a", "#8f2418", "#e0713a"]), f"M{n(x)} {n(y)}l-6 -3l3 -5l5 2l5 -3l1 6l-3 5Z")
    creeper = '<path d="M-326 2Q-338 -50 -322 -104M-324 -60Q-316 -80 -318 -104" stroke="#5f3a20" stroke-width="4" fill="none"/>' + vine.fill()

    planks = Ink()
    for k, x in enumerate(range(-46, 236, 11)):
        planks.add(["#8a4b33", "#97553a", "#7d4230", "#914f36"][k * 3 % 4], rect(x, -330, 10, 280))
    grain = "".join(f"M{n(-40 + r() * 270)} {n(-300 + r() * 230)}v{n(6 + r() * 18)}" for _ in range(60))
    bales, straw, shade, string = [], [], [], []
    for x, y, w, h in ((44, -32, 50, 31), (96, -32, 50, 31), (58, -63, 50, 31), (110, -63, 37, 31), (80, -94, 48, 31), (76, -222, 38, 24)):
        bales.append(rect(x, y, w, h))
        bit = lambda x=x, y=y, w=w, h=h: f"M{n(x + 2 + r() * (w - 9))} {n(y + 3 + r() * (h - 6))}l{n(3 + r() * 5)} {n(-2 + r() * 4)}"  # noqa: E731
        straw += [bit() for _ in range(9)]
        shade += [bit() for _ in range(7)]
        string.append(f"M{n(x + w * .3)} {y}v{h}M{n(x + w * .7)} {y}v{h}{rect(x, y, w, h)}")
    hay = (f'<path d="{"".join(bales)}" fill="#e0b64e"/><path d="{"".join(straw)}" stroke="#f6dc8a" stroke-width="1.5"/><path d="{"".join(shade)}" stroke="#b1842c" stroke-width="1.3"/>'
        f'<path d="{"".join(string)}" stroke="#8c6420" stroke-width="1.4" fill="none"/>')

    def leaf(x, k):
        return (f'<path d="M{x} -4V-150H{x + k * 60}V-4Z" fill="#6d3826"/><path d="{"".join(f"M{x + k * (12 + i * 12)} -4V-150" for i in range(4))}" stroke="#4f2719" stroke-width="1.5"/>'
                f'<path d="M{x} -140H{x + k * 60}M{x} -14H{x + k * 60}M{x} -77H{x + k * 60}M{x + k * 3} -80L{x + k * 57} -138M{x + k * 3} -17L{x + k * 57} -74" stroke="#d9c7a6" stroke-width="5"/>')

    ridge, rim = Ink(), []
    for k in range(15):
        for q in (1, -1):
            x, y = 95 + q * (k + .5) / 15 * 160, -326 + (k + .5) / 15 * 160
            c = math.sqrt(.5)
            p = lambda px, py, x=x, y=y, q=q, c=c: f"{n(x + (px - q * py) * c)} {n(y + (q * px + py) * c)}"  # noqa: E731
            ridge.add(tl[(k * 2 + (q > 0)) % 5], f"M{p(-7, 3)}Q{p(-7, -8)} {p(0, -8)}Q{p(7, -8)} {p(7, 3)}Z")
            rim.append(f"M{p(-4, -2)}Q{p(-3, -6)} {p(0, -6)}")
    barn = ('<clipPath id="hfb"><path d="M-46 -58V-190L95 -318L236 -190V-58Z"/></clipPath><g clip-path="url(#hfb)">' + planks.fill() + f'<path d="{grain}" stroke="#5e2f20" stroke-width="1.2" opacity=".6"/>'
        f'<path d="M-80 -160L95 -318L270 -160V-134L95 -290L-80 -134Z" fill="#2b1608" opacity=".34"/></g>'
            + stones(-48, -60, 286, 60, 21, st, 24, 12, "#a08a64") + f'<path d="M-48 -60H238" stroke="#4f2719" stroke-width="5"/><path d="M37 -154h116v154h-116z" fill="#4f2719"/><path d="M42 -149h106v149h-106z" fill="{dark_in}"/>'
                f'<path d="M69 -250h52v52h-52z" fill="#d9c7a6"/><path d="M74 -245h42v47h-42z" fill="{dark_in}"/>' + hay
            + '<path d="M50 0L62 -112M64 0L74 -112M52 -20h13M54 -42h13M57 -64h13M59 -86h13" stroke="#b98253" stroke-width="3"/><path d="M42 -149h106v12h-106Z" fill="#000000" opacity=".3"/>' + leaf(37, -1) + leaf(153, 1)
                + '<path d="M-28 -158H218" stroke="#3b2a22" stroke-width="5"/>'
            '<path d="M95 -276V-262M95 -268h26M118 -268v20" stroke="#3b2a22" stroke-width="4" fill="none"/><path d="M118 -248q5 5 0 9q-5 -1 -3 -5" stroke="#59616c" stroke-width="2.5" fill="none"/>'
                '<path d="M-70 -166L95 -330L260 -166L248 -154L95 -304L-58 -154Z" fill="#8d4126"/>'
            + ridge.fill() + f'<path d="{"".join(rim)}" stroke="#e29a72" stroke-width="1.2" fill="none"/><path d="M95 -352v20M83 -348h24M107 -348l-6 -4M107 -348l-6 4" stroke="#2f3640" stroke-width="2.2" fill="none"/>'
                f'<path d="M88 -356q3 -9 10 -7l5 -4l-1 6q-2 7 -8 7Z" fill="#2f3640"/>')
    silo = (f'<path d="M252 0V-236H322V0Z" fill="url(#hfm)"/><path d="{"".join(f"M252 {n(-10 - k * 10.5)}H322" for k in range(22))}" stroke="#7c868f" stroke-width="1.2" opacity=".7"/>'
        f'<path d="M248 -236Q287 -290 326 -236Z" fill="#aab4bd"/><path d="M287 -264V-236M268 -254L262 -236M306 -254L312 -236" stroke="#7c868f" stroke-width="1.5"/>'
            f'<path d="M306 0V-240M316 0V-240{"".join(f"M306 {n(-8 - k * 11.5)}h10" for k in range(20))}" stroke="#59616c" stroke-width="1.8"/>')

    def wheel(x, q):
        return (f'<circle cx="{x}" cy="{-q}" r="{q}" fill="#23262b"/><circle cx="{x}" cy="{-q}" r="{n(q * .86)}" fill="none" stroke="#3d424a" stroke-width="{n(q * .16)}" stroke-dasharray="{n(q * .16)} {n(q * .14)}"/>'
            f'<circle cx="{x}" cy="{-q}" r="{n(q * .55)}" fill="#e8b23c"/><circle cx="{x}" cy="{-q}" r="{n(q * .2)}" fill="#8a6420"/>')

    tractor = ('<g transform="translate(150 16)"><ellipse cx="54" cy="0" rx="82" ry="5" fill="#0b2239" opacity=".25"/>'
        '<path d="M40 -34V-54Q42 -60 50 -60H100Q110 -60 110 -48V-26H40ZM-4 -40V-56Q8 -60 40 -54V-34H-4ZM-2 -106H52V-112H4Z" fill="#2f6fa8"/><path d="M46 -52H104M106 -46V-30" stroke="#5f9bd0" stroke-width="2.5"/>'
               '<path d="M62 -48h26v12h-26Z" fill="#1f4a72"/><path d="M66 -48v12M72 -48v12M78 -48v12M84 -48v12" stroke="#5f9bd0"/><path d="M92 -60V-86" stroke="#3b424b" stroke-width="4"/>'
               f'<path d="M0 -56L6 -104H44L48 -56Z" fill="#cfe4f0" opacity=".85"/><path d="M0 -56L6 -104H44L48 -56M26 -104V-56" stroke="#1f4a72" stroke-width="3.5" fill="none"/>'
                   f'<circle cx="108" cy="-50" r="4" fill="{"#ffe9a6" if on else "#f3f1ea"}"/>{wheel(8, 31)}{wheel(94, 20)}<path d="M-26 -40Q-22 -68 10 -68Q34 -66 40 -46" stroke="#1f4a72" stroke-width="6" fill="none"/></g>')

    def bale(x, y, q):
        return (f'<ellipse cx="{n(x + q * .3)}" cy="{y + 1}" rx="{n(q * 1.35)}" ry="{n(q * .14)}" fill="#0b2239" opacity=".22"/><path d="M{x} {y - 2 * q}H{n(x + q * 1.1)}a{n(q * .5)} {q} 0 0 1 0 {2 * q}H{x}Z" fill="#c4943a"/>'
            f'<path d="{"".join(f"M{n(x + q * .1)} {n(y - 2 * q + q * .3 * (k + .6))}h{n(q * 1.2)}" for k in range(5))}" stroke="#e6c266" stroke-width="1.8"/>'
                f'<circle cx="{x}" cy="{y - q}" r="{q}" fill="#dcb04a"/>'
                    f'<path d="M{n(x - q * .78)} {y - q}a{n(q * .78)} {n(q * .78)} 0 1 1 {n(q * .78)} {n(q * .78)}a{n(q * .6)} {n(q * .6)} 0 1 1 {n(q * .55)} {n(-q * .75)}a{n(q * .4)} {n(q * .4)} 0 1 1 {n(-q * .4)} {n(-q * .35)}" '
                        f'stroke="#a57826" stroke-width="2" fill="none"/>')

    def hen(x, y, c, k):
        return (f'<g transform="translate({x} {y}) scale({k} 1)"><path d="M-3 -4v5M3 -4v5" stroke="#d9902c" stroke-width="1.8"/><path d="M-13 -20Q-10 -10 -8 -6Q0 -1 8 -6Q13 -12 11 -24L6 -25Q4 -16 -4 -15Z{oval(9, -25, 4.5, 4.5)}" fill="{c}"/>'
                '<path d="M13 -26l5 1.500l-5 1.500Z" fill="#e8a23a"/><path d="M6 -29q1 -4 3 -1q2 -4 4 1ZM11 -21q2 4 -1 4Z" fill="#c8352b"/><circle cx="10.5" cy="-26" r=".9" fill="#20262f"/></g>')

    return (f'<defs>{spill_def(u)}<linearGradient id="hfm"><stop offset="0" stop-color="#dfe5ea"/><stop offset=".35" stop-color="#c3ccd4"/><stop offset="1" stop-color="#8b969f"/></linearGradient>'
        f'</defs>{silo}{house}{creeper}{barn}{lantern(-46, -78, on)}'
            + (spill(42, 106, 2, 60, u) + spill(-204, 32, 6, 46, u) if on else "") + bale(-262, 20, 20) + bale(-222, 26, 23) + tractor + hen(-110, 18, "#f3efe6", 1) + hen(-78, 26, "#a5562c", -1) + hen(-46, 16, "#d9a24a", 1))


def mobile_home(on: bool) -> str:
    """A mobile home on its blocks, its deck and its parasol. 680 wide, wheels at y = 278."""
    u, G, top, x0, x1, m, d = "hh", 255, 118, 40, 500, 270, 251
    clad = "".join(f"M{x0} {y}H{x1}" for y in range(top + 16, G, 9))

    def win(x, y, w, h, k):
        return window(x, y, w, h, on, nx=k, ny=1) + f'<path d="M{x - 6} {y + h + 3}h{w + 12}v5h{-w - 12}Z" fill="#f4f7f8"/>'

    blocks = "".join(f'<path d="{rect(x, G + 7, 26, 9)}{rect(x - 2, G + 16, 30, 9)}" fill="#aab0b5" stroke="#7d848b"/>' for x in (66, 216, 350, 456))
    deck = (f'<path d="M{x1 + 2} {d}h138v8h-138z" fill="#a5713f"/><path d="M{x1 + 2} {d + 1.5}h138" stroke="#cf9a63" stroke-width="2"/><path d="{"".join(rect(x1 + x, d + 8, 7, 24) for x in (10, 66, 126))}" fill="#7a4c29"/>'
        f'<path d="M{x1 + 140} {d + 8}h14v9h12v9h12" stroke="#a5713f" stroke-width="5" fill="none"/>'
            f'<path d="{"".join(f"M{x1 + x} {d}v-32" for x in (132, 100, 68))}" stroke="#a5713f" stroke-width="4"/><path d="M{x1 + 64} {d - 32}h74M{x1 + 64} {d - 18}h74" stroke="#c48d57" stroke-width="3.5"/>'
            f'<g transform="translate({x1 + 46} {d})"><path d="M0 0V-100" stroke="#e9e3d6" stroke-width="3.5"/><path d="M-50 -76Q0 -128 50 -76Q42 -82 34 -76Q25 -83 17 -76Q8 -83 0 -76Q-8 -83 -17 -76Q-25 -83 -34 -76Q-42 -82 -50 -76Z" fill="#fff"/>'
            '<path d="M-34 -76Q-24 -102 0 -103Q-10 -92 -17 -76Q-25 -83 -34 -76ZM34 -76Q24 -102 0 -103Q10 -92 17 -76Q25 -83 34 -76Z" fill="#e8743b"/><path d="M-22 -26H22" stroke="#f4f4f1" stroke-width="4"/>'
                '<path d="M-15 -24L-19 0M15 -24L19 0" stroke="#aab4bd" stroke-width="2.5"/><path d="M-40 0V-16H-27V0M-40 -16V-34" stroke="#3a8f86" stroke-width="3.5" fill="none"/></g>')
    return (f'<defs>{spill_def(u)}</defs><path d="M{x0 - 16} {top + 7}V{top - 4}L{m} {top - 34}L{x1 + 16} {top - 4}V{top + 7}Z" fill="#8795a1"/><path d="M{x0 + 16} {top + 6}L{m} {top - 23}L{x1 - 16} {top + 6}Z" fill="#a8c4bd"/>'
        f'<circle cx="{m}" cy="{top - 8}" r="6" fill="#f4f7f8" stroke="#5f6d78" stroke-width="2"/>'
            f'<path d="M116 {top - 14}V{top - 36}h12v19" fill="#aab4bd"/><path d="M112 {top - 36}h20" stroke="#6b7685" stroke-width="3.5"/><path d="{rect(x0, top + 5, x1 - x0, G - top - 4)}" fill="#8fb0a8"/>'
                f'<path d="{clad}" stroke="#6f938a" stroke-width="1.3"/><path d="M{x0} {top + 7}H{x1}v11H{x0}Z" fill="#1c2430" opacity=".25"/>'
            + win(66, top + 36, 96, 48, 3) + flowers(68, top + 98, 92, 18, 17, ["#e0483c", "#ffd166", "#f0a9c8"]) + f'<path d="M66 {top + 94}h96v12h-96Z" fill="#a5713f"/>' + win(330, top + 36, 60, 44, 2)
            + f'<path d="{rect(206, top + 26, 46, G - top - 26)}" fill="#f4f7f8"/>'
                f'<path d="{rect(211, top + 31, 36, G - top - 31)}" fill="#e8743b"/>' + window(217, top + 38, 24, 34, on, "#f4f7f8", 1, 2) + f'<circle cx="241" cy="{top + 88}" r="2.6" fill="#59616c"/>'
            + window(417, top + 33, 34, G - top - 36, on, "#f4f7f8", 1, 1) + window(456, top + 33, 34, G - top - 36, on, "#f4f7f8", 1, 1)
            + f'<path d="{rect(x0 - 18, top + 1, x1 - x0 + 36, 6)}" fill="#f4f7f8"/><path d="{rect(x0 - 2, G - 1, x1 - x0 + 4, 8)}" fill="#4e5963"/>{blocks}<circle cx="{m}" cy="{G + 13}" r="13" fill="#22262c"/>'
                f'<circle cx="{m}" cy="{G + 13}" r="6" fill="#aab4bd"/>{deck}{lantern(x1 + 10, top + 40, on)}'
            f'<path d="M202 {G + 8}h54v8h-54ZM196 {G + 16}h66v8h-66Z" fill="#a5713f"/>' + (spill(416, 76, G + 8, 26, u) if on else ""))


def blue_house(on: bool) -> str:
    """The blue house with its solar roof. 900 wide, foot at y = 645."""
    pane = 'url(#hbg)' if on else "#b9d9ec"
    grad = "".join(vert("hb" + k, a, b) for k, a, b in (("w", "#3f6790", "#48607f"), ("v", "#375a80", "#405874"), ("r", "#ff6a2a", "#f6461a"), ("p", "#1f63dc", "#1450bd"), ("g", "#fff0a0", "#ffd94a"), ("d", "#17d0b4", "#0bb79c")))
    def win(x, w):
        p = (w - 40) / 2
        return (f'<path d="{rect(x, 412, w, 138)}" fill="#a5680f"/><path d="{rect(x + 12, 423, p, 118)}{rect(x + 28 + p, 423, p, 118)}" fill="{pane}"/>'
            f'<path d="M{x + 12} 482H{x + w - 12}M{n(x + 12 + p / 2)} 423v118M{n(x + 28 + p * 1.5)} 423v118" stroke="#a5680f" stroke-width="4.5"/>'
                f'<path d="M{x - 6} 404h{w + 12}v10H{x - 6}ZM{x - 8} 548h{w + 16}v11H{x - 8}Z" fill="#c98a2c"/><path d="M{x + 12} 426h{w - 24}" stroke="#0c1f38" stroke-width="7" opacity=".22"/>'
                f'<path d="M{x + 24} 536L{n(x + p + 6)} 440M{n(x + 42 + p)} 536L{x + w - 22} 440" stroke="#fff" stroke-width="9" opacity=".4"/>')
    r = Rng(64)
    courses, joints, warm = [], [], []
    for k, y in enumerate(range(172, 344, 12)):  # the tiles of the long slope
        a, b = 638 + (y - 160) * .99, 1085 + (y - 160) * 1.227
        courses.append(f"M{n(a)} {y}H{n(b)}")
        for q in range(int((b - a) / 18)):
            x = a + 9 + q * 18 + (k % 2) * 9
            if x < b:
                joints.append(f"M{n(x)} {y}l3 -12")
                if r() < .16:
                    warm.append(f"M{n(x)} {y}l3 -12h16l-1 12Z")
    boards = "".join(f"M{n(max(445, 638 - (y - 190) * 1.206))} {y}H{n(min(820, 638 + (y - 190) * 1.137)) if y < 350 else 1285}" for y in range(214, 686, 16))
    cells = "".join(f"M{a} 197h62l60 103h-62Z" for a in (756, 820, 948, 1012))
    return (f'<defs>{grad}</defs><g transform="translate(-414 -45)"><path d="M445 350L638 190L820 350V690H445Z" fill="url(#hbw)"/><path d="M820 345H1285V690H820Z" fill="url(#hbv)"/><path d="M820 345H1285V372H820Z" fill="#0c1f38" opacity=".25"/>'
            f'<path d="{boards}" stroke="#0c1f38" stroke-width="2.4" opacity=".2"/><path d="{boards}" stroke="#ffffff" stroke-width="1.4" opacity=".1" transform="translate(0 3)"/><path d="M445 668H1285V690H445Z" fill="#7d8794"/>'
                '<path d="M638 160H1085L1312 345V356H832Z" fill="url(#hbr)"/>'
                f'<path d="{"".join(warm)}" fill="#ffb27a" opacity=".35"/><path d="{"".join(courses)}{"".join(joints)}" stroke="#7a1f04" stroke-width="2" fill="none" opacity=".38"/>'
            '<path d="M830 342H1312V357H830Z" fill="#dd3a10"/><path d="M414 345L638 163L834 340V357H820L638 197L446 357H414Z" fill="url(#hbr)"/><path d="M416 344L638 164L832 341" stroke="#ff9a4a" stroke-width="6" fill="none"/>'
                '<path d="M660 160L730 190H772V160Z" fill="#c43c10"/>' + stones(678, 74, 92, 98, 12, ["#a8583c", "#b9684a", "#98492f", "#c47a5a"], 24, 11, "#d8c8b4")
            + '<path d="M664 62h120v14h-120ZM670 48h108v14h-108Z" fill="#c9c1b4"/><path d="M688 48v-22h20v22ZM736 48v-22h20v22Z" fill="#b5613c"/><path d="M684 24h28v6h-28ZM732 24h28v6h-28Z" fill="#8e4526"/>'
                '<path d="M752 74h18v98h-18Z" fill="#1c1208" opacity=".2"/>'
            f'<path d="{cells}" fill="url(#hbp)" stroke="#cfe0ff" stroke-width="5"/><path d="M786 249H913M978 249H1105" stroke="#cfe0ff" stroke-width="4"/>'
                f'<circle cx="638" cy="286" r="25" fill="#17304f" stroke="#5a7796" stroke-width="4"/>' + win(531, 210) + win(1057, 178)
            + f'<path d="M880 414H1010V668H880Z" fill="#1b3350"/><path d="M882 420h112v250h-112z" fill="url(#hbd)"/><path d="M917 465h42v44h-42z" fill="{"#ffe680" if on else "#b9d9ec"}"/><circle cx="894" cy="556" r="8" fill="#e6c25a"/>'
                f'<path d="M855 669h177v21h-177z" fill="#8593a3"/></g>')


# ----------------------------------------------------------------------------- trees and plants
FOLIAGE = {  # (shade, body, lit, highlight) by day, then by night
    "cherry": (200, 200, 21, ["#c4688f", "#e08fb1", "#f3b5cc", "#fff0f5"], ["#5c3050", "#84466a", "#ab6488", "#d695b0"]),
    "maple": (215, 205, 33, ["#8a2c14", "#bd4a1c", "#e27a2c", "#f8b850"], ["#3c1a1c", "#642a20", "#94482a", "#c4803e"]),
    "gold": (170, 160, 47, ["#a4631a", "#cf8a26", "#ecb141", "#fbdf84"], ["#4a3018", "#74501e", "#a07a30", "#cda650"]),
    "green": (195, 185, 55, ["#36692f", "#4c8a40", "#6cac54", "#a5d47c"], ["#14301f", "#1f4630", "#2f6040", "#4f8558"]),
}


def crown(name: str, dark: bool) -> str:
    """A broad tree: clumps of foliage carried by limbs that show between them, each clump shaded
    below and lit from the top-left, single leaves around the edge. Leaves are round-capped dots."""
    h, w, seed, day, dusk = FOLIAGE[name]
    tones, (bark, groove) = (dusk, ("#33262a", "#1f171c")) if dark else (day, ("#6b4a34", "#4a3122"))
    r = Rng(seed)
    r()
    clumps = [(-.22, -.86, .15), (.06, -.93, .16), (.27, -.8, .15), (-.37, -.68, .14), (.4, -.63, .14), (0, -.74, .17), (-.2, -.66, .16), (.2, -.62, .16), (-.42, -.5, .13), (.43, -.46, .12),
              (-.24, -.47, .14), (.25, -.44, .13), (.02, -.53, .15), (-.08, -.8, .11), (.14, -.77, .11)]

    def leaves(points, color, size):
        d, px, py = [], None, None
        for x, y in points:
            x, y = round(x), round(y)
            d.append(f"M{x} {y}h0" if px is None else f"m{x - px} {y - py}h0")
            px, py = x, y
        return f'<path d="{"".join(d)}" stroke="{color}" stroke-width="{size}" stroke-linecap="round" fill="none"/>'

    def limb(x1, y1, x2, y2, a, b, bend):
        mx, my = (x1 + x2) / 2 + bend, (y1 + y2) / 2
        return f"M{n(x1 - a)} {n(y1)}Q{n(mx - (a + b) / 2)} {n(my)} {n(x2 - b)} {n(y2)}H{n(x2 + b)}Q{n(mx + (a + b) / 2)} {n(my)} {n(x1 + a)} {n(y1)}Z"

    t = w * .034
    wood = "".join(limb(x * t * .6, -h * (.2 + .16 * abs(y)), x * w, y * h + q * h * .2, t * .42, t * .12, x * w * -.12) for x, y, q in clumps[:13])
    out = [f'<ellipse cx="{n(w * .04)}" cy="1" rx="{n(w * .4)}" ry="{n(h * .026)}" fill="#0b2239" opacity=".18"/>'
        f'<path d="M{n(-t * 2.4)} 2Q{n(-t * .9)} {n(-h * .03)} {n(-t * .8)} {n(-h * .16)}T{n(-t * .55)} {n(-h * .42)}H{n(t * .55)}Q{n(t * .6)} {n(-h * .2)} {n(t * .9)} {n(-h * .12)}Q{n(t)} {n(-h * .02)} {n(t * 2.6)} 2Q{n(t)} -3 0 '
            f'1Q{n(-t)} -3 {n(-t * 2.4)} 2Z{wood}" fill="{bark}"/>'
           f'<path d="M{n(-t * .3)} -3Q{n(-t * .4)} {n(-h * .1)} {n(-t * .2)} {n(-h * .24)}M{n(t * .25)} -4Q{n(t * .1)} {n(-h * .12)} {n(t * .3)} {n(-h * .3)}M{n(t * .7)} {n(-h * .03)}Q{n(t * .4)} {n(-h * .14)} {n(t * .55)} '
               f'{n(-h * .26)}" stroke="{groove}" stroke-width="{n(t * .2)}" fill="none"/>']
    size = [n(w * k) for k in (.05, .036, .028, .019)]
    for b in range(0, len(clumps), 5):
        tone: list[list[tuple[float, float]]] = [[], [], [], []]
        for kx, ky, q in clumps[b:b + 5]:
            x, y, q = kx * w, ky * h, q * w
            for i, (count, ox, oy, spread) in enumerate(((46, .06, .1, .98), (52, -.04, -.06, .94), (40, -.2, -.26, .74), (22, -.3, -.42, .58))):
                for _ in range(count):
                    a, d = r() * 6.283, math.sqrt(r()) * spread
                    tone[i].append((x + ox * q + math.cos(a) * d * q, y + oy * q + math.sin(a) * d * q * .78))
        out += [leaves(p, tones[i], size[i]) for i, p in enumerate(tone)]
    edge: list[list[tuple[float, float]]] = [[], []]
    for k in range(70):
        a = r() * 6.283
        edge[k % 2].append((math.cos(a) * w * .5 * (.93 + r() * .12), -h * .67 + math.sin(a) * h * .34 * (.95 + r() * .12)))
    return "".join(out) + leaves(edge[0], tones[1], size[3]) + leaves(edge[1], tones[2], size[3])


def fir(_on: bool) -> str:
    """A fir under the snow."""
    tiers = [(0, 30, 34), (24, 27, 32), (47, 23, 30), (68, 18, 28), (86, 12, 26)]
    s = '<ellipse cx="0" cy="1" rx="30" ry="4" fill="#9db4cc" opacity=".5"/><path d="M-4 2L-3 -14H3L4 2Z" fill="#5b4030"/>'
    for k, (b, w, h) in enumerate(tiers):
        tip, m = -12 - b - h, n(-12 - b - h * .35)
        s += (f'<path d="M0 {tip}Q{n(w * .45)} {m} {w} {-10 - b}Q{n(w * .8)} {-14 - b} {n(w * .62)} {-9 - b}Q{n(w * .4)} {-13 - b} {n(w * .22)} {-8 - b}Q0 {-13 - b} {n(-w * .22)} {-8 - b}Q{n(-w * .4)} {-13 - b} {n(-w * .62)} '
            f'{-9 - b}Q{n(-w * .8)} {-14 - b} {-w} {-10 - b}Q{n(-w * .45)} {m} 0 {tip}Z" fill="{["#1f5340", "#255d48", "#2b6750", "#317058", "#377a60"][k]}"/>'
              f'<path d="M0 {tip}Q{n(w * .4)} {n(-12 - b - h * .4)} {n(w * .86)} {-13.5 - b}Q{n(w * .5)} {-17 - b} {n(w * .32)} {-19 - b}Q{n(w * .1)} {-16 - b} {n(-w * .05)} {-21 - b}Q{n(-w * .3)} {-16 - b} {n(-w * .8)} '
                  f'{-13.5 - b}Q{n(-w * .4)} {n(-12 - b - h * .4)} 0 {tip}Z" fill="#fff" opacity="{.95 if k % 2 else .86}"/>')
    return s


def pine(_on: bool, flip: int = 1) -> str:
    """A maritime pine leaning with the wind."""
    s = ('<ellipse cx="0" cy="1" rx="26" ry="4" fill="#5a4a2a" opacity=".25"/><path d="M-5 2Q2 -50 -8 -104Q-4 -108 0 -106Q10 -50 6 2Z" fill="#8a5a3e"/>'
        '<path d="M-1 -20q3 -3 5 0M-2 -40q3 -3 6 0M-3 -60q3 -3 6 0M-5 -80q3 -3 6 0" stroke="#5f3a26" stroke-width="1.5" fill="none"/><path d="M-4 -84L-30 -104M-3 -92L20 -112" stroke="#8a5a3e" stroke-width="3.5"/>')
    r, tones = Rng(39), (("#24523a", 9, 26), ("#37734f", 7, 34), ("#54946a", 4.6, 26), ("#86bd8c", 2.8, 16))
    s += '<path d="M-4 -98Q-14 -112 -26 -122M-4 -100Q2 -118 8 -130M-24 -100L-40 -108M14 -108L34 -114" stroke="#7a4c34" stroke-width="2.6" stroke-linecap="round" fill="none"/>'
    for a, b, rx, ry in ((-36, -107, 27, 9), (26, -114, 29, 9), (-8, -120, 35, 11), (-24, -132, 26, 9), (12, -138, 29, 10)):  # flat pads of needles, shaded below
        for k, (c, size, count) in enumerate(tones):
            d = []
            for _ in range(count):
                t, q = r() * 6.283, math.sqrt(r()) * (.98 - k * .1)
                d.append(f"M{n(a + math.cos(t) * q * rx - k * 1.4)} {n(b + math.sin(t) * q * ry * .8 + 3 - k * 2.4)}h0")
            s += f'<path d="{"".join(d)}" stroke="{c}" stroke-width="{size}" stroke-linecap="round"/>'
    return s if flip > 0 else f'<g transform="scale(-1 1)">{s}</g>'


def cypress(_on: bool) -> str:
    return ('<ellipse cx="0" cy="1" rx="13" ry="3" fill="#1d3a1a" opacity=".25"/><path d="M-2 2V-12H2V2Z" fill="#6b4a30"/><path d="M0 -124Q-14 -78 -13 -38Q-12 -8 0 -6Q12 -8 13 -38Q14 -78 0 -124Z" fill="#2f5d40"/>'
        '<path d="M0 -124Q-5 -78 -4 -40Q-4 -14 0 -6Q12 -8 13 -38Q14 -78 0 -124Z" fill="#3d7350"/>'
            '<path d="M3 -96q3 12 2 24M6 -68q3 14 1 28M-5 -84q-3 14 -2 26" stroke="#5a9068" stroke-width="1.8" fill="none"/>')


def lavender(_on: bool) -> str:
    """A row of five lavender bushes."""
    base, stems, spikes, shine = [], [], [], []
    for k, q in enumerate((0, 3, -1, 2, 0)):
        x = k * 21
        base.append(oval(x, -2, 9, 4.5))
        for i, up in enumerate((0, 4, 6, 8, 6, 5, 1)):
            stems.append(f"M{x - 3 + i} -3Q{n(x - 4 + i * 1.4)} -10 {x - 9 + i * 3} {-15 - q - up}")
            spikes.append(f"M{x - 9 + i * 3} {-14 - q - up}l{n((i - 3) * .5)} -6.5")
            shine.append(f"M{x - 9.5 + i * 3} {-16 - q - up}l{n((i - 3) * .4)} -3")
    return (f'<path d="{"".join(base)}" fill="#7c9a6a"/><path d="{"".join(stems)}" stroke="#7c9a6a" stroke-width=".9" fill="none"/><path d="{"".join(spikes)}" stroke="#8a6cc6" stroke-width="2.3" stroke-linecap="round"/>'
        f'<path d="{"".join(shine)}" stroke="#b49be0" stroke-width=".9" stroke-linecap="round"/>')


DRAWINGS = {
    "chalet": chalet, "longhouse": longhouse, "lighthouse": lighthouse, "keeper": keeper, "farmhouse": farmhouse, "farm": farm, "mobile-home": mobile_home, "blue-house": blue_house,
    "fir": fir, "pine": pine, "pine-left": lambda on: pine(on, -1), "cypress": cypress, "lavender": lavender,
    "hydrangea": lambda _on: flowers(0, 0, 70, 34, 77, ["#e58ab4", "#f0a9c8", "#6f8fd8"]),
}


@cache
def drawing(name: str, dark: bool) -> str:
    if name in FOLIAGE:
        return crown(name, dark)
    svg = DRAWINGS[name](dark)
    return night(svg, snow=name in ("chalet", "fir", "city-lamp", "country-church") or name.startswith("town-"), lamplight=name in LAMPLIT) if dark else svg


def art(name: str, x: float, y: float, s: float, dark: bool) -> str:
    """A drawing placed in a scene, its foot (or its origin) at (x, y)."""
    return f'<g transform="translate({n(x)} {n(y)}) scale({s})"><!--art:{name}-->{drawing(name, dark)}<!--/art--></g>'

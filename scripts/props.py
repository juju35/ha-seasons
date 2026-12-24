"""The things that furnish the scenes — boats, instruments, stalls, tables, small town houses — drawn like the
houses (houses.py): in their own units, by day and by night, and placed with `art()`. Unless told otherwise the
foot of a drawing is at y = 0 and it is centred on x = 0.
"""
from __future__ import annotations

import math
import random
from functools import partial

from houses import DRAWINGS, GRANITE, Rng, n, oval, rect, stones


def grad(gid: str, stops, across: bool = False) -> str:
    """A linear gradient from (offset, colour, opacity) stops, top to bottom or left to right."""
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="{int(across)}" y2="{int(not across)}">'
            + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>")


def p(d: str, fill: str = "none", stroke: str = "", w: float = 1, extra: str = "") -> str:
    """One path: filled, stroked with round ends, or both."""
    line = f' stroke="{stroke}" stroke-width="{n(w)}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{line}{f" {extra}" if extra else ""}/>'


ROUND = [(0, "#0b1424", .34), (.3, "#0b1424", .08), (.55, "#ffffff", .22), (.8, "#0b1424", .06), (1, "#0b1424", .3)]  # the light on something round


# ----------------------------------------------------------------------------- by the lake
def rowboat(_on: bool) -> str:
    """A clinker-built rowing boat with its oars, floating: the origin is on the waterline. 210 long."""
    hull = "M-104 -36Q-20 -16 98 -32L88 2H-84Q-98 -14 -104 -36Z"
    strakes = "".join(f"M{-102 + k * 5} {-28 + k * 8}Q-10 {-10 + k * 6} {96 - k * 3} {-24 + k * 8}" for k in range(3))
    shine = "".join(f"M{x} {y}q14 -3 28 0t26 0" for x, y in ((-80, 9), (-16, 11), (38, 9), (-62, 18), (4, 20), (-34, 28)))
    return (f'<defs>{grad("rbh", [(0, "#ffffff", .16), (.5, "#ffffff", 0), (1, "#1c1208", .4)])}</defs>' + p(shine, stroke="#7a4a2a", w=4, extra='opacity=".35"')
            + p("M-98 -34Q-20 -22 92 -31Q-10 -40 -98 -34Z", "#4a2c18") + p("M-46 -31L-42 -24H-20L-18 -30ZM22 -30L24 -24H48L50 -31Z", "#c89a62") + p(hull, "#a4683c") + p(hull, "url(#rbh)")
            + p(strakes, stroke="#5a3418", w=1.8, extra='opacity=".7"') + p("M-105 -37Q-20 -17 99 -33", stroke="#e0b67c", w=4.5) + p("M-90 -8Q0 0 91 -8L88 2H-84Z", "#2f5d50")
            + p("M-30 -26L-84 12M34 -27L96 10", stroke="#d8b483", w=3.6) + p("M-84 12l-18 11l-5 -5l15 -11ZM96 10l20 10l4 -5l-17 -11Z", "#d8b483") + p("M-34 -31v7M38 -32v7", stroke="#3a3a40", w=3)
            + p("M-88 4Q-40 -1 0 3T92 3Q40 8 0 7T-88 4Z", "#ffffff", extra='opacity=".7"'))


# ----------------------------------------------------------------------------- the band
def guitar(_on: bool) -> str:
    """An acoustic guitar standing on its tail, the neck up: 340 high, the sound hole at the origin."""
    body = "M-58 62C-62 20 -36 8 -34 -14C-32 -34 -50 -46 -46 -72C-42 -100 -18 -108 0 -108C18 -108 42 -100 46 -72C50 -46 32 -34 34 -14C36 8 62 20 58 62C54 98 26 106 0 106C-26 106 -54 98 -58 62Z"
    frets = "".join(f"M{-6.5} {-112 - k * (13 - k * .45):.1f}h13" for k in range(12))
    pegs = "".join(oval(s * 14, -258 + k * 13, 4, 3) for s in (-1, 1) for k in range(3))
    strings = "".join(f"M{n(-4.5 + k * 1.8)} 52V-244" for k in range(6))
    return (f'<defs>{grad("gtb", [(0, "#7a3410", .75), (.18, "#c4691e", .2), (.5, "#ffd694", .35), (.82, "#c4691e", .2), (1, "#7a3410", .75)], True)}</defs>'
            + p(body, "#d98a3a", "#5a2a10", 5) + p(body, "url(#gtb)") + p("M-40 40q30 10 40 -4M-30 74q26 8 56 2M14 -80q-16 6 -30 0", stroke="#8a4a18", w=1.2, extra='opacity=".5"')
            + '<circle cx="0" cy="-10" r="23" fill="#f0dcb0"/><circle cx="0" cy="-10" r="19.5" fill="#5a2a10"/><circle cx="0" cy="-10" r="17" fill="#1a0e06"/>'
            + p("M20 4q22 6 20 34q-14 6 -24 -4q-8 -14 4 -30Z", "#3a1c0e") + p("M-26 50h52l4 10h-60Z", "#2a160c") + p("M-14 52h28", stroke="#f4eee0", w=2.4)
            + p("M-8 -26H8V-236H-8Z", "#2e1a10") + p("M-8 -96Q0 -104 8 -96V-112H-8Z", "#7a4420") + p(frets, stroke="#c9c4b8", w=1.6) + p(oval(0, -150, 2, 2) + oval(0, -176, 2, 2), "#f4eee0")
            + p("M-9 -236H9L13 -284Q0 -276 -13 -284Z", "#7a4420", "#3a1c0e", 2) + p(pegs, "#e4dfd2") + p(strings, stroke="#f0ece0", w=.7, extra='opacity=".85"'))


def drums(_on: bool) -> str:
    """A drum kit seen from the front: bass drum, toms, snare, cymbals. 260 wide."""
    red, rim, chrome, dark = "#b3262e", "#e8e4da", "#c3cad2", "#5b6673"

    def shell(x, y, w, h, tilt=0):
        lugs = "".join(f"M{n(x - w * .5 + w * k / 4)} {y + 4}v{h - 8}" for k in range(1, 4))
        return (f'<g transform="rotate({tilt} {x} {y})">' + p(f"M{x - w / 2} {y}V{y + h}Q{x} {y + h + 9} {x + w / 2} {y + h}V{y}Z", red) + p(f"M{x - w / 2} {y}V{y + h}Q{x} {y + h + 9} {x + w / 2} {y + h}V{y}Z", "url(#drr)")
                + p(lugs, stroke=chrome, w=2.4) + p(f"M{x - w / 2} {y + h - 2}Q{x} {y + h + 7} {x + w / 2} {y + h - 2}", stroke=chrome, w=3.4)
                + f'<ellipse cx="{x}" cy="{y}" rx="{w / 2 + 1}" ry="7" fill="#f6f3ea" stroke="{chrome}" stroke-width="3"/></g>')

    def cymbal(x, y, w, tilt):
        return (p(f"M{x} {y}V0M{x - 13} 0L{x} -20L{x + 13} 0", stroke=dark, w=2.6) + f'<g transform="rotate({tilt} {x} {y})"><ellipse cx="{x}" cy="{y}" rx="{w}" ry="5.5" fill="#d9ab3c"/>'
                + p(f"M{x - w * .8} {y - 1}Q{x} {y - 5} {x + w * .8} {y - 1}M{x - w * .5} {y - 2}Q{x} {y - 4.5} {x + w * .5} {y - 2}", stroke="#f6dc8a", w=1.4) + f'<ellipse cx="{x}" cy="{y - 3}" rx="7" ry="3.6" fill="#f0c860"/></g>')
    lugs = "".join(f"M{n(50 * math.cos(a))} {n(-54 + 50 * math.sin(a))}L{n(57 * math.cos(a))} {n(-54 + 57 * math.sin(a))}" for a in (math.pi * k / 5 for k in range(10)))
    return (f'<defs>{grad("drr", ROUND, True)}</defs>' + cymbal(-112, -146, 34, -12) + cymbal(112, -154, 38, 10) + p("M-30 -96V-118M30 -96V-118", stroke=dark, w=4) + shell(-31, -146, 48, 34, -8) + shell(31, -146, 52, 36, 8)
            + p("M-88 -52L-74 0M-60 -52L-76 0", stroke=dark, w=2.6) + shell(-74, -72, 52, 22) + p("M66 -6V-20M104 -6V-20", stroke=dark, w=3) + shell(85, -80, 56, 64)
            + f'<circle cx="0" cy="-54" r="55" fill="{red}"/><circle cx="0" cy="-54" r="50" fill="{chrome}"/><circle cx="0" cy="-54" r="47" fill="#f8f5ec"/>' + p(lugs, stroke=chrome, w=5)
            + p("M-36 -84Q-14 -100 14 -97", stroke="#ffffff", w=5) + p("M0 -36c-22 -14 -20 -32 -8 -32q7 0 8 9q1 -9 8 -9c12 0 14 18 -8 32Z", red) + p("M-44 -20L-58 0M44 -20L58 0", stroke=dark, w=4.5)
            + p("M-34 -12Q0 6 34 -12", stroke=rim, w=1.4, extra='opacity=".6"'))


def accordion(_on: bool) -> str:
    """A piano accordion, its bellows half open: 200 wide, 130 high, centred on the origin."""
    folds = "".join(f"M{-44 + k * 11} {-62 + abs(k - 4)}V{62 - abs(k - 4)}" for k in range(9))
    whites = "".join(f"M52 {-56 + k * 11}h26" for k in range(11))
    blacks = "".join(rect(64, -59 + k * 11, 14, 5) for k in (1, 2, 4, 5, 6, 8, 9))
    buttons = "".join(oval(-84 + (k % 4) * 9, -44 + (k // 4) * 12, 2.6, 2.6) for k in range(32))
    return (f'<defs>{grad("accordion-round", ROUND, True)}</defs>' + p("M-48 -60Q0 -68 48 -60V60Q0 68 -48 60Z", "#8a1a22") + p(folds, stroke="#3a0a10", w=3.6) + p(folds.replace("M-", "M-"), stroke="#e0b04a", w=1, extra='transform="translate(3 0)"')
            + p("M-94 -58Q-96 -66 -86 -66H-46V66H-86Q-96 66 -94 58Z", "#c8202a") + p("M94 -58Q96 -66 86 -66H46V66H86Q96 66 94 58Z", "#c8202a") + p("M-94 -58Q-96 -66 -86 -66H-46V66H-86Q-96 66 -94 58Z", "url(#accordion-round)")
            + p(buttons, "#f4f0e6") + p("M50 -60H80V60H50Z", "#f8f5ec", "#3a0a10", 1.4) + p(whites, stroke="#8a8478", w=1.1) + p(blacks, "#1c1c22") + p("M84 -50V50", stroke="#e0b04a", w=3) + p("M-90 -52V52", stroke="#e0b04a", w=2)
            + p("M-88 -60Q-40 -96 0 -84T88 -60", stroke="#3a2418", w=5))


# ----------------------------------------------------------------------------- the garden
def tea_table(_on: bool) -> str:
    """A garden table under an embroidered cloth, laid for breakfast, and its two iron chairs. 330 wide."""
    iron, china, blue = "#4f5a58", "#fbf8f0", "#5a7ec0"

    def chair(x, f):
        back = f"M{x} -84C{x - 6 * f} -150 {x - 4 * f} -168 {x + 18 * f} -170S{x + 44 * f} -150 {x + 40 * f} -84"
        scroll = f"M{x + 20 * f} -88V-158M{x + 20 * f} -120q{-14 * f} -4 {-12 * f} -18t{12 * f} -8M{x + 20 * f} -120q{14 * f} -4 {12 * f} -18t{-12 * f} -8"
        return p(f"M{x} -84L{x - 6 * f} 0M{x + 40 * f} -84L{x + 46 * f} 0M{x + 8 * f} -80L{x + 6 * f} -6M{x + 32 * f} -80L{x + 34 * f} -6", stroke=iron, w=4.5) + p(back, stroke=iron, w=5) + p(scroll, stroke=iron, w=2.8) + (
            f'<ellipse cx="{x + 20 * f}" cy="-84" rx="27" ry="7" fill="#e58ab4" stroke="{iron}" stroke-width="2.4"/>')
    folds = "".join(f"M{x} {y}q{q} 24 {q * 2} 46" for x, y, q in ((-70, -98, -3), (-44, -93, -2), (-14, -90, 1), (18, -90, 1), (46, -93, 3), (72, -98, 3)))
    hem = "M-92 -56" + "".join(f"q{n(92 / 8)} {8 if k % 2 else 13} {n(92 / 4)} 0" for k in range(8))
    cup = lambda x, y: (f'<ellipse cx="{x}" cy="{y + 1}" rx="15" ry="4" fill="{china}" stroke="#c9d2e0" stroke-width="1"/>' + p(f"M{x - 9} {y - 13}H{x + 9}Q{x + 8} {y - 1} {x} {y}Q{x - 8} {y - 1} {x - 9} {y - 13}Z", china)  # noqa: E731
                        + p(f"M{x + 9} {y - 11}q8 0 5 6t-8 2", stroke=china, w=2.2) + p(f"M{x - 8.6} {y - 8.5}H{x + 8.6}", stroke=blue, w=1.4) + f'<ellipse cx="{x}" cy="{y - 13}" rx="8" ry="2" fill="#7a4a28"/>')
    return (f'<defs>{grad("ttc", ROUND, True)}</defs>' + chair(-150, 1) + chair(150, -1) + p("M0 -60V-8M0 -14Q-6 -6 -34 0M0 -14Q6 -6 34 0", stroke=iron, w=6)
            + p("M-86 -104L-92 -56" + hem[8:] + "L86 -104Z", "#f7f3ea") + p("M-86 -104L-92 -56" + hem[8:] + "L86 -104Z", "url(#ttc)") + p(folds, stroke="#b9b2a2", w=2.2, extra='opacity=".6"') + p(hem, stroke="#e07a98", w=2)
            + '<ellipse cx="0" cy="-104" rx="87" ry="14" fill="#fffdf6"/><ellipse cx="0" cy="-104" rx="76" ry="11" fill="none" stroke="#e9b5c4" stroke-width="1.4" stroke-dasharray="5 4"/>'
            + p("M-22 -112C-28 -138 -14 -146 0 -146S28 -138 22 -112Q0 -104 -22 -112Z", china) + p("M-22 -112C-28 -138 -14 -146 0 -146S28 -138 22 -112Q0 -104 -22 -112Z", "url(#ttc)") + p("M22 -122q12 -2 20 -18", stroke=china, w=6)
            + p("M-23 -136q-18 0 -16 12t18 8", stroke=china, w=4) + p("M-12 -146q12 -9 24 0Z", china) + p(oval(0, -153, 3.4, 3.4), blue) + p("M-8 -126q8 -10 8 0q0 -10 8 0q-2 8 -8 10q-6 -2 -8 -10Z", "#e8507a") + cup(-52, -102) + cup(56, -101)
            + '<ellipse cx="-4" cy="-97" rx="20" ry="5" fill="#dfe6ee"/>' + p("M-20 -99q6 -11 14 -7q-8 2 -6 8ZM-4 -98q6 -11 15 -6q-9 1 -8 7Z", "#c9822e", "#8f5618", 1) + p("M34 -110v-14h12v14Z", "#e8a83a") + p("M33 -126h14v4h-14Z", "#c23b38"))


# ----------------------------------------------------------------------------- pictures and lamps
def painting(_on: bool, autumn: bool = False) -> str:
    """A landscape in oils — a river, a village and its steeple, hills — in a gilt frame. 200 by 150, its corner at the origin."""
    sky, far, mid, near, tree, lit = (("#f2d8a4", "#c99a6a", "#b8743a", "#8a4a22", "#a83c1a", "#e8963a") if autumn else ("#a9cde6", "#8fa9b4", "#7f9f62", "#587f40", "#3c6632", "#8fb35c"))
    r, leaves, high = Rng(17 if autumn else 9), [], []
    for cx, cy, w in ((48, 72, 15), (62, 80, 11), (150, 84, 9)):
        for _ in range(26):
            a, d = r() * 6.283, math.sqrt(r())
            (leaves if r() < .68 else high).append(f"M{n(cx + math.cos(a) * d * w)} {n(cy + math.sin(a) * d * w)}h0")
    gilt = "".join(f"M{x} 6v-3M{x} 147v-3" for x in range(14, 192, 8)) + "".join(f"M6 {y}h-3M197 {y}h-3" for y in range(14, 142, 8))
    return (p("M6 8H206V158H6Z", "#000000", extra='opacity=".16"') + p("M0 0H200V150H0Z", "#9a6e2c") + p("M2 2H198L186 14H14V136L2 148Z", "#e2b860") + p("M198 2V148H2L14 136H186V14Z", "#6e4a18") + p(gilt, stroke="#f6dc96", w=2, extra='opacity=".7"')
            + p("M14 14H186V136H14Z", "#f4ecd8") + p("M22 22H178V128H22Z", sky) + p("M22 44q30 -10 62 -2t94 -6V22H22Z", "#ffffff", extra='opacity=".32"') + p("M22 74Q48 50 76 66T126 58T178 70V128H22Z", far)
            + p("M22 88Q60 72 104 84T178 80V128H22Z", mid) + p("M112 82V68h16v14ZM132 83V72h12v11Z", "#ead9ba") + p("M109 69L120 59L131 69ZM129 73L138 65L147 73Z", "#a5492f") + p("M103 82V54h7v28Z", "#d8c49a")
            + p("M102 55L106.5 40L111 55Z", "#54606e")
            + p("M178 100Q140 94 118 100T84 114T96 128H150Q116 118 140 110T178 108Z", "#c4dcea") + p("M22 104Q50 92 86 104Q70 112 88 128H22Z", near) + p("M47 104V80M61 104V86M150 98V88", stroke="#4a3020", w=3)
            + p("".join(leaves), stroke=tree, w=7) + p("".join(high), stroke=lit, w=4.6) + p("M22 22H178V128H22Z", stroke="#5a3e18", w=1.6) + p("M22 70L84 22H112L22 94Z", "#ffffff", extra='opacity=".07"'))


def pendant(on: bool, tone: str = "#2f6a58") -> str:
    """An enamelled lamp hanging from its flex: the ceiling rose at y = -300, the rim of the shade at the origin."""
    shade = "M-56 0C-54 -30 -34 -50 -14 -54H14C34 -50 54 -30 56 0Z"
    return (f'<defs>{grad("pds", ROUND, True)}</defs>' + p("M0 -300V-70", stroke="#2a2a2a", w=2.6) + p("M-8 -54V-70Q0 -78 8 -70V-54Z", "#b98d3e") + p("M-8 -62H8", stroke="#7a5a20", w=2)
            + f'<ellipse cx="0" cy="0" rx="56" ry="9" fill="{"#ffe9a6" if on else "#e9e4d6"}"/>' + p(oval(0, 1, 15, 13), "#fff0a0" if on else "#faf6ea") + p(shade + "M-56 0Q0 14 56 0", tone) + p(shade, "url(#pds)")
            + p("M-56 0Q0 13 56 0", stroke="#f1e7cf", w=3) + p("M-40 -16Q-34 -36 -16 -46", stroke="#ffffff", w=4, extra='opacity=".45"'))


# ----------------------------------------------------------------------------- towns in the distance
TOWN = [  # wall, stone, roof, shutters, storeys, width — five small houses for a snowy street
    ("#c9b190", "#a08a6c", "#8a4a36", "#4a6a58", 2, 168), ("#a9b7cc", "#7f8da3", "#56607a", "#2f4a6e", 3, 156), ("#b98f74", "#8c6a54", "#5e5048", "#6e3a34", 2, 176),
    ("#d8c99a", "#a89868", "#7a4a3c", "#3f6a6a", 3, 164), ("#a6a0a8", "#7c7680", "#4e5566", "#7a4a4a", 2, 160)]


def town_house(on: bool, k: int, menorah: bool = False) -> str:
    """A small stone house in the snow: quoins, shutters, a dormer, a lamp by the door. About 170 wide."""
    wall, stone, roof, blind, storeys, w = TOWN[k]
    r, u = Rng(71 + k), f"tn{k}"
    h, x = 44 + storeys * 52, -w / 2
    top, rise = -h, w * .44
    joints = "".join(f"M{n(x + 12 + r() * (w - 40))} {n(-14 - r() * (h - 24))}h{n(8 + r() * 14)}" for _ in range(24))
    quoin = "".join(rect(x if s < 0 else -x - (13 if q % 2 else 9), top + q * 11, 13 if q % 2 else 9, 9.6) for s in (-1, 1) for q in range(int(h // 11)))
    tiles = "".join(f"M{n(x * (1 - q / 7) - 4)} {n(top - rise * q / 7)}H{n(-x * (1 - q / 7) + 4)}" for q in range(1, 6))
    o = (f'<defs>{grad(u, [(0, "#0b1424", .3), (.16, "#0b1424", .1), (.5, "#ffffff", .08), (1, "#0b1424", 0)], True)}</defs>' + p(rect(x, top, w, h), wall) + p(joints, stroke=stone, w=3, extra='opacity=".5"') + p(quoin, stone))
    front = p(f"M{n(x)} {top}L0 {n(top - rise)}L{n(-x)} {top}Z", wall) + p(f"M-5 {n(top - rise * .62)}a7 7 0 1 0 10 0Z", "#ffe08a" if on else "#4a5a6e", stone, 2)
    chim = p(rect(w * .2, top - rise * .98, 20, rise * .6), "#96604a") + p("".join(f"M{n(w * .2)} {n(top - rise * .98 + q * 7)}h20" for q in range(1, 5)), stroke="#6e4434", w=1) + p(f"M{n(w * .2 - 3)} {n(top - rise * .98)}q13 -13 26 0Z", "#ffffff")
    slope = p(f"M{n(x - 12)} {top + 6}L0 {n(top - rise - 8)}L{n(-x + 12)} {top + 6}L{n(-x + 2)} {top + 6}L0 {n(top - rise + 8)}L{n(x - 2)} {top + 6}Z", roof)
    snow = p((f"M{n(x - 14)} {top + 5}Q{n(x * .5 - 8)} {n(top - rise * .56 - 9)} 0 {n(top - rise - 15)}Q{n(-x * .5 + 8)} {n(top - rise * .56 - 9)} {n(-x + 14)} {top + 5}"
              f"q-7 3 -10 -2Q{n(-x * .5)} {n(top - rise * .5)} 0 {n(top - rise)}Q{n(x * .5)} {n(top - rise * .5)} {n(x + 4)} {top + 3}q-8 6 -18 2Z"), "#ffffff")
    icicles = "".join(f"M{n(x + 4 + q * w / 13)} {n(top + 2)}l2 {n(6 + r() * 9)}l2 {-6}Z" for q in range(13))
    o += chim + front + p(tiles, stroke=stone, w=1.2, extra='opacity=".28"') + slope + snow
    cols = (-w * .27, w * .27)
    for f in range(storeys):
        y = top + 16 + f * 52
        for c, cx in enumerate(cols if f < storeys - 1 else cols[1:]):
            lit = on and r() < .75
            o += (p(rect(cx - 24, y, 9, 34) + rect(cx + 15, y, 9, 34), blind) + p("".join(f"M{n(cx + a)} {y + 5 + q * 6}h7" for a in (-23, 16) for q in range(5)), stroke="#10181c", w=1, extra='opacity=".3"')
                  + p(rect(cx - 14, y - 3, 28, 39), "#f1ece0") + p(rect(cx - 11, y, 22, 33), "#ffe08a" if lit else "#5b7086")
                  + ("" if lit else p(f"M{n(cx - 11)} {y + 22}L{n(cx + 6)} {y}h5V{y + 6}L{n(cx - 8)} {y + 33}h-3Z", "#a9bccb", extra='opacity=".5"'))
                  + p(f"M{n(cx)} {y}v33M{n(cx - 11)} {y + 11}h22M{n(cx - 11)} {y + 22}h22", stroke="#f1ece0", w=2) + p(f"M{n(cx - 17)} {y + 37}q17 -6 34 0v4h-34Z", "#ffffff"))
            if menorah and lit and c == 0:
                o += p("".join(f"M{n(cx - 8 + q * 2)} {y + 32}v{-7 if q != 4 else -10}" for q in range(9)), stroke="#8a5a20", w=.9) + p("".join(oval(cx - 8 + q * 2, y + (23.6 if q != 4 else 20.6), .9, 1.5) for q in range(9)), "#fff0a0")
    dx = -w * .24
    o += (p(f"M{n(dx - 19)} 0V-50Q{n(dx)} -66 {n(dx + 19)} -50V0Z", stone) + p(f"M{n(dx - 13)} 0V-46Q{n(dx)} -58 {n(dx + 13)} -46V0Z", blind)
            + p(f"M{n(dx)} 0V-52M{n(dx - 9)} -40h6v14h-6ZM{n(dx + 3)} -40h6v14h-6Z", stroke="#10181c", w=1.2, extra='opacity=".45"')
          + p(oval(dx, -44, 5.5, 5.5), stroke="#3f7a4a", w=3) + p(f"M{n(dx - 4)} -39l4 -3l4 3l-1 -5h-6Z", "#c23b38") + p(rect(dx + 24, -50, 7, 10), "#ffe39a" if on else "#dfe6ec", "#2b313c", 1.6) + p(f"M{n(dx - 24)} 1q24 -8 48 0Z", "#ffffff"))
    return o + p(rect(x, top, w, h), f"url(#{u})") + p(icicles, "#e4edf6") + p(f"M{n(x - 6)} 2Q{n(x + 20)} -10 {n(x + 44)} 1ZM{n(-x - 60)} 2Q{n(-x - 24)} -14 {n(-x + 8)} 2Z", "#ffffff")


def city_lamp(on: bool) -> str:
    """A cast-iron street lamp under the snow. 330 high."""
    iron, glass = "#262b36", "#ffe39a" if on else "#dfe8f0"
    return (p("M-20 0H20L16 -12H11L8 -44H-8L-11 -12H-16Z", iron) + p("M-5 -40L-3.5 -236H3.5L5 -40Z", iron) + p("M-1.5 -44V-234", stroke="#5b6678", w=1.4) + p("M-9 -66h18v6h-18ZM-8 -150h16v5h-16ZM-9 -236h18v6h-18Z", iron)
            + p("M-4 -206c-22 2 -24 -16 -12 -16q7 1 4 8M4 -206c22 2 24 -16 12 -16q-7 1 -4 8", stroke=iron, w=3) + p("M-13 -240L-20 -284H20L13 -240Z", glass) + ("" if on else p("M-11 -244L-16 -280H-7L-4 -244Z", "#ffffff", extra='opacity=".6"'))
            + p("M-13 -240L-20 -284H20L13 -240ZM0 -240V-284", stroke=iron, w=3.4) + p("M-26 -284H26L14 -300Q0 -308 -14 -300Z", iron) + p("M0 -304v-12", stroke=iron, w=4) + p("M-24 -286Q-16 -304 0 -307T24 -286Q12 -292 0 -290T-24 -286Z", "#ffffff"))


OLD_TOWN = [("#d9ad84", "#b98a62", "#8f5f42", 150, 3), ("#cf9f78", "#a97c58", "#a04a34", 118, 2), ("#e0b98f", "#bb9468", "#6e6a4e", 172, 3), ("#d2a680", "#a8805c", "#94583c", 134, 2)]


def rooftops(on: bool, k: int) -> str:
    """An old quarter of an Indian town, one house of it: arched windows, a carved balcony, a parapet strung with lights. 160 wide."""
    wall, shade, trim, h, floors = OLD_TOWN[k]
    r = Rng(31 + k)
    o = p(rect(-80, -h, 160, h), wall) + p(rect(-80, -h, 22, h), "#2a1408", extra='opacity=".12"') + p("".join(f"M{n(-60 + r() * 110)} {n(-8 - r() * (h - 20))}h{n(8 + r() * 14)}" for _ in range(14)), stroke=shade, w=2.4, extra='opacity=".5"')
    o += p("M-84 " + str(-h) + "h168v-7h-168Z", trim) + p("".join(f"M{-82 + q * 15} {-h - 7}v-9a5.5 6 0 0 1 11 0v9Z" for q in range(11)), wall) + p("".join(f"M{-80 + q * 10} {-h}v5" for q in range(17)), stroke=trim, w=3)
    for f in range(floors):
        y = -h + 18 + f * 44
        for c in range(3):
            x, lit = -48 + c * 48, on and r() < .72
            o += p(f"M{x - 14} {y + 30}V{y + 10}Q{x - 13} {y - 1} {x} {y - 6}Q{x + 13} {y - 1} {x + 14} {y + 10}V{y + 30}Z", trim) + p(f"M{x - 10} {y + 30}V{y + 11}Q{x - 9} {y + 3} {x} {y - 1}Q{x + 9} {y + 3} {x + 10} {y + 11}V{y + 30}Z",
                    "#ffcf70" if lit else "#5a3a2c")
            o += p(f"M{x} {y - 1}v31M{x - 10} {y + 14}h20", stroke=trim, w=1.6)
        if f == 0:
            o += p(f"M-70 {y + 30}h140v5h-140Z", trim) + p("".join(f"M{-66 + q * 8} {y + 30}v-10" for q in range(17)) + f"M-68 {y + 20}H68", stroke=trim, w=1.6) + p("".join(f"M{x} {y + 35}l5 9l5 -9Z" for x in (-60, -30, 0, 30, 54)), trim)
    if k % 2:  # a rooftop pavilion, or a water tank and washing
        o += p(f"M-34 {-h - 16}v-22h5v22ZM29 {-h - 16}v-22h5v22ZM-4 {-h - 16}v-22h8v22Z", shade) + p(f"M-42 {-h - 38}h84l-8 -6h-68Z", trim) + p(f"M-30 {-h - 44}Q-28 {-h - 70} 0 {-h - 76}Q28 {-h - 70} 30 {-h - 44}Z",
                wall) + p(f"M0 {-h - 76}v-10M-14 {-h - 46}q0 -18 10 -27M14 {-h - 46}q0 -18 -10 -27", stroke=trim, w=2)
    else:
        o += p(rect(26, -h - 40, 34, 24), shade) + p(f"M24 {-h - 40}h38v-5h-38Z", trim) + p(f"M-62 {-h - 16}v-24M8 {-h - 16}v-24M-62 {-h - 38}Q-26 {-h - 31} 8 {-h - 38}", stroke="#6a4a38", w=1.8) + p(f"M-54 {-h - 36}h14v15h-14Z",
                "#c8503a") + p(f"M-34 {-h - 34}h12v17h-12Z", "#3a7a8a") + p(f"M-16 {-h - 34}h15v12h-15Z", "#e8c050")
    return o


MEDINA = [("#ecd6ac", "#c8ab7c", 118, "dome"), ("#e2c694", "#bd9c68", 152, "terrace"), ("#f0deb8", "#cdb386", 96, "stairs"), ("#e6cda0", "#c0a272", 136, "tower")]


def medina(on: bool, k: int) -> str:
    """A whitewashed house of the medina: horseshoe windows behind lattices, a cedar door, a roof terrace. 160 wide."""
    wall, shade, h, crown = MEDINA[k]
    r, teal, cedar = Rng(47 + k), "#2f7f86", "#7a4c2a"
    o = ""
    if crown == "dome":
        o += p(f"M-46 {-h}v-12h92v12Z", wall) + p(f"M-42 {-h - 12}Q-44 {-h - 54} 0 {-h - 62}Q44 {-h - 54} 42 {-h - 12}Z", wall) + p(f"M-42 {-h - 12}Q-44 {-h - 54} 0 {-h - 62}Q-24 {-h - 44} -22 {-h - 12}Z", shade,
                extra='opacity=".6"') + p(f"M0 {-h - 62}v-14", stroke="#c89a3a", w=3) + p(oval(0, -h - 78, 3.4, 3.4), "#c89a3a")
    elif crown == "tower":
        o += p(rect(18, -h - 58, 46, 58), wall) + p(rect(18, -h - 58, 10, 58), shade, extra='opacity=".6"') + p(f"M14 {-h - 58}h54v-7h-54Z", shade) + p("".join(f"M{16 + q * 10} {-h - 65}v-8h6v8Z" for q in range(5)),
                wall) + p(f"M33 {-h - 14}v-20q8 -12 16 0v20Z", "#ffcf70" if on else "#5a4230")
    o += p(rect(-80, -h, 160, h), wall) + p(rect(-80, -h, 24, h), shade, extra='opacity=".45"') + p("".join(f"M{n(-50 + r() * 100)} {n(-6 - r() * (h - 16))}q8 -3 {n(12 + r() * 16)} 0" for _ in range(10)), stroke=shade, w=2.6, extra='opacity=".55"')
    if crown == "stairs":
        o += p(f"M80 0V{-h + 26}h-14v16h-13v16h-13v16h-13V0Z", shade, extra='opacity=".75"')
    o += p(f"M-83 {-h}h166v-6h-166Z", shade) + p("".join(f"M{-82 + q * 21} {-h - 6}v-7h4v-6h7v6h4v7Z" for q in range(8)), wall)
    if crown == "terrace":
        o += p(f"M-60 {-h - 6}v-34M52 {-h - 6}v-34", stroke=cedar, w=3.4) + p(f"M-68 {-h - 38}Q-34 {-h - 30} -4 {-h - 38}T60 {-h - 38}l-4 -7H-64Z", "#c8503a") + p("".join(f"M{-62 + q * 24} {-h - 44}l2 8" for q in range(5)), stroke="#f6e8cc", w=5)
    floors = 2 if h > 110 else 1
    for f in range(floors):
        y = -h + 20 + f * 46
        for x in ((-40, 0, 40) if f == 0 else (-42, 34)):
            lit = on and r() < .7
            o += (p(f"M{x - 13} {y + 30}V{y + 11}a13 14 0 0 1 26 0V{y + 30}Z", "#f8ecd0") + p(f"M{x - 9} {y + 30}V{y + 14}q-3 -5 1 -10q8 -8 16 0q4 5 1 10V{y + 30}Z", "#ffcf70" if lit else "#5a4230")
                  + p(f"M{x - 9} {y + 28}l18 -16M{x + 9} {y + 28}l-18 -16M{x} {y + 30}v-28M{x - 9} {y + 20}h18", stroke=cedar, w=1.4) + p(f"M{x - 15} {y + 31}h30v4h-30Z", teal))
    x = -4 if floors == 2 else 36
    return o + p(f"M{x - 17} 0V-34a17 18 0 0 1 34 0V0Z", teal) + p(f"M{x - 12} 0V-32a12 14 0 0 1 24 0V0Z", cedar) + p(f"M{x} 0V-45M{x - 8} -12h.1M{x - 8} -22h.1M{x + 8} -12h.1M{x + 8} -22h.1M{x - 8} -32h.1M{x + 8} -32h.1", stroke="#e6c25a", w=2)


# ----------------------------------------------------------------------------- the pub
def pub(on: bool) -> str:
    """An Irish thatched pub: limewashed stone, roped thatch, a half door. 330 wide."""
    r, straw, dark, pale = Rng(61), [], [], []
    roof = "M-172 -84Q-168 -168 -112 -186H112Q168 -168 172 -84"
    eave = "".join(f"Q{n(172 - 344 * (q + .5) / 14)} {-70 if q % 2 else -74} {n(172 - 344 * (q + 1) / 14)} -84" for q in range(14))
    for _ in range(190):
        t, v = r() * 2 - 1, r()
        x, y = t * (112 + 50 * v), -178 + 88 * v
        (straw if r() < .5 else dark if r() < .6 else pale).append(f"M{n(x)} {n(y)}l{n(t * 5)} {n(9 + r() * 9)}")
    green, glass = "#23603a", "#ffe08a" if on else "#86a9bd"

    def win(x):
        return (p(rect(x - 27, -70, 54, 48), "#e8e2d2") + p(rect(x - 23, -66, 46, 40), green) + p(rect(x - 19, -62, 38, 32), glass) + ("" if on else p(f"M{x - 19} -40L{x + 8} -62h11v5L{x - 12} -30h-7Z", "#dcebf2", extra='opacity=".55"'))
                + p(f"M{x} -62v32M{x - 19} -46h38", stroke=green, w=3) + p(rect(x - 29, -24, 58, 9), "#7a4a22") + p("".join(f"M{n(x - 26 + r() * 52)} {n(-28 - r() * 7)}h0" for _ in range(20)), stroke="#4f8a44", w=6)
                + p("".join(f"M{n(x - 26 + r() * 52)} {n(-29 - r() * 8)}h0" for _ in range(11)), stroke="#d8344a", w=5) + p("".join(f"M{n(x - 24 + r() * 48)} {n(-30 - r() * 7)}h0" for _ in range(6)), stroke="#f4c84a", w=4))
    rough = "".join(f"M{n(-140 + r() * 270)} {n(-78 + r() * 60)}q6 -3 {n(8 + r() * 14)} 0" for _ in range(34))
    chimney = lambda x: stones(x, -216, 32, 50, int(200 + x), GRANITE[:5], 15, 9) + p(rect(x - 4, -222, 40, 8), "#7d766c") + p(f"M{x + 6} -222v-13h8v13ZM{x + 19} -222v-13h8v13Z", "#a8603e")  # noqa: E731
    return (f'<defs>{grad("pbt", [(0, "#ffffff", .2), (.4, "#ffffff", 0), (1, "#2a1604", .42)])}</defs>' + chimney(-128) + chimney(96) + p("M-150 0L-148 -92H148L150 0Z", "#f7f3e8") + p(rough, stroke="#cfc7b4", w=2.6)
            + p("M-148 -92H148V-74H-148Z", "#1c2430", extra='opacity=".26"') + stones(-150, -15, 300, 15, 66, GRANITE, 22, 7.5, "#8f887e") + win(-88) + win(88)
            + p("M-31 0V-82H31V0Z", "#c9c1b4") + p("M-23 0V-76H23V0Z", "#a3221c") + p("M-23 -38H23M-11 -38V0M0 -38V0M11 -38V0", stroke="#5e100c", w=2) + p("M-15 -69H15V-46H-15Z", glass) + p("M0 -69V-46M-15 -57H15", stroke="#a3221c", w=2.4)
            + p(oval(16, -31, 2.6, 2.6), "#e6c25a") + p("M-36 0h72v7h-72Z", "#b0a89a") + p("M-36 -92h72v15h-72Z", green) + p("M-22 -84.500h44", stroke="#e6c25a", w=4, extra='stroke-dasharray="6 4"')
            + p(rect(38, -66, 11, 17), "#ffe39a" if on else "#e6ecf0", "#22262e", 2.4)
            + p(roof + eave + "Z", "#c4923c") + p("".join(dark), stroke="#8a5e20", w=2) + p("".join(straw), stroke="#a97a2c", w=2) + p("".join(pale), stroke="#e6c070", w=1.8) + p(roof + eave + "Z", "url(#pbt)")
            + p("M-118 -184Q0 -200 118 -184L112 -166" + "".join(f"L{n(112 - 224 * (q + .5) / 9)} -157L{n(112 - 224 * (q + 1) / 9)} -166" for q in range(9)) + "Z", "#a97a2c")
            + p("M-112 -174L-88 -166L-62 -175L-38 -166L-12 -176L12 -166L38 -176L62 -166L88 -175L112 -167", stroke="#6e4a18", w=2.2)
            + p("M-150 -118Q0 -130 150 -118M-160 -100Q0 -111 160 -100", stroke="#7a5420", w=1.8, extra='opacity=".7"'))


# ----------------------------------------------------------------------------- stalls, tables, floats
def stall(_on: bool) -> str:
    """A fairground stall of gingerbread hearts: a planked counter, a scalloped awning. 300 wide."""
    r, red, cream, wood = Rng(23), "#c23330", "#f6f0e0", "#a8703a"

    def heart(x, y, s, c):
        d = f"M{n(x)} {n(y + s)}C{n(x - s * 1.5)} {n(y - s * .1)} {n(x - s * .9)} {n(y - s)} {n(x)} {n(y - s * .35)}C{n(x + s * .9)} {n(y - s)} {n(x + s * 1.5)} {n(y - s * .1)} {n(x)} {n(y + s)}Z"
        return p(d, c)
    hang = ""
    for k in range(7):
        x, y = -114 + k * 38, -170 + (k % 2) * 12
        hang += p(f"M{x - 6} -214L{x} {y - 9}L{x + 6} -214", stroke=("#2f6fc0", red, "#3f8a4a")[k % 3], w=2.4) + heart(x, y, 17, "#5e2e0e") + heart(x, y - 1, 15.5,
                "#8e4a1c") + p(f"M{x} {y + 9}C{x - 16} {y - 1} {x - 10} {y - 9} {x} {y - 4}C{x + 10} {y - 9} {x + 16} {y - 1} {x} {y + 9}Z", stroke="#fbf2e0", w=1.7, extra='stroke-dasharray=".1 3.4"') + p(f"M{x - 7} {y}q3 -4 5 0t5 0t5 -1",
                stroke="#f6a8c0", w=1.8)
    stripes = "".join(f"M{-150 + k * 30} -262L{-162 + k * 32.4:.0f} -222h16.2L{-135 + k * 30} -262Z" for k in range(10))
    scallop = "M-162 -222" + "".join("q8.1 15 16.2 0" for _ in range(20)) + "Z"
    planks = "".join(f"M{-140 + k * 28} -96V0" for k in range(1, 10)) + "".join(f"M{n(-136 + r() * 260)} {n(-88 + r() * 80)}v{n(6 + r() * 14)}" for _ in range(22))
    jars = "".join(p(rect(x, -128, 24, 26), "#dfeaf0") + p("".join(f"M{n(x + 4 + r() * 16)} {n(-122 + r() * 18)}h0" for _ in range(14)), stroke=c, w=5) + p(rect(x - 1, -134, 26, 7), "#8a5a2a") for x,
            c in ((-126, "#d8344a"), (-94, "#f0b030"), (-62, "#4a9a5a")))
    return (f'<defs>{grad("sla", [(0, "#ffffff", .25), (.6, "#ffffff", 0), (1, "#1c1208", .25)])}</defs>' + p("M-138 -222V-96H138V-222Z", "#4a2e18") + p("M-138 -222V-180H138V-222Z", "#1c1008", extra='opacity=".45"')
            + p("M-140 -222h9V0h-9ZM131 -222h9V0h-9Z", "#7a4c24") + hang
            + p("M-128 -104q14 -18 28 0ZM-96 -104h40v-8h-40Z", "#b57a3c", extra='opacity="0"') + jars + p("M10 -104h108v-7h-108Z", "#e8dcc4")
            + "".join(heart(24 + k * 20, -118, 10, "#8e4a1c") + p(f"M{20 + k * 20} -119h8", stroke="#fbf2e0", w=1.6) for k in range(5))
            + p("M-150 -104H150V-92H-150Z", "#c8925a") + p("M-140 -92H140V0H-140Z", wood) + p(planks, stroke="#6a4020", w=1.6, extra='opacity=".6"') + p("M-140 -92H140V-80H-140Z", "#1c1008", extra='opacity=".25"') + heart(0, -44, 26, red)
            + heart(0, -46, 21, "#d8504a") + p("M-10 -50q5 -7 10 0t10 0", stroke=cream, w=3)
            + p("M-150 -262H150L162 -222H-162Z", cream) + p(stripes, red) + p(scallop, cream) + p("".join(f"M{-162 + k * 32.4:.0f} -222q8.1 15 16.2 0Z" for k in range(10)), red) + p("M-150 -262H150L162 -222H-162Z", "url(#sla)")
            + p("M-152 -264H152v6H-152Z", "#8a5a2a"))


def small_tent(_on: bool, tone: str) -> str:
    """A small marquee: guyed canvas in stripes, a scalloped valance, an open front with tables. 380 wide."""
    lines = [-190 + k * 38 for k in range(11)]
    roof = "".join(f"M0 -196Q{n(a * .42)} -136 {a} -104H{a + 38}Q{n((a + 38) * .42)} -136 0 -196Z" for a in lines[:-1:2])
    drop = "".join(f"M{a} -104h38v12q-19 14 -38 0Z" for a in lines[:-1:2])
    side = "".join(f"M{a} -92H{a + 38}V0H{a}Z" for a in lines[:-1:2] if not -80 < a + 19 < 80)
    return (f'<defs>{grad("smt" + tone[1:], [(0, "#ffffff", .1), (.5, "#ffffff", .14), (.51, "#0b1424", .04), (1, "#0b1424", .26)], True)}</defs>' + p("M-190 -96H190V0H-190Z", "#f1ece0") + p(side, tone) + p("M-76 0V-92H76V0Z", "#3a2a1c")
            + p("M-60 -30H-8v5h-52ZM12 -30H62v5H12ZM-54 -25l-4 25M-14 -25l4 25M18 -25l-4 25M56 -25l4 25", "#b98a52", "#8a6234", 2.4) + p("M-46 -30v-9h7v9ZM-28 -30v-9h7v9ZM30 -30v-9h7v9Z", "#f0b838")
            + p("M-46 -39h7M-28 -39h7M30 -39h7", stroke="#ffffff", w=3.4)
            + p("M-76 -92Q-70 -40 -84 0H-76ZM76 -92Q70 -40 84 0H76Z", "#d8cfbc") + p("M0 -196Q-80 -136 -190 -104H190Q80 -136 0 -196Z", "#f6f2e6") + p(roof, tone) + p("M-190 -104H190v12" + "q-19 14 -38 0" * 10 + "Z", "#f6f2e6") + p(drop, tone)
            + p("M0 -196Q-80 -136 -190 -104v12H190v-12Q80 -136 0 -196Z", f"url(#smt{tone[1:]})") + p("M-190 -104L-214 0M190 -104L214 0", stroke="#8a7a62", w=1.6) + p("M0 -194v-34", stroke="#7a5a34", w=3.4)
            + p("M0 -228q18 5 34 0v14q-16 5 -34 0Z", tone))


def blanket(_on: bool, k: int) -> str:
    """Second-hand things laid out on a blanket at the free market. 200 wide."""
    cloth, stripe = (("#c8503c", "#f2d8b0"), ("#e6cf9e", "#b8743a"), ("#4f7fb8", "#e4ecf4"), ("#e8b83a", "#a84a2a"))[k]
    bands = "".join(f"M{-92 + q * 26} -26L{n(-110 + q * 31)} 8h9L{-84 + q * 26} -26Z" for q in range(8))
    fringe = "".join(f"M{n(-110 + q * 7.6)} 8v6" for q in range(30))
    o = p("M-92 -26H92L110 8H-110Z", cloth) + p(bands, stripe, extra='opacity=".6"') + p(fringe, stroke=stripe, w=2) + p("M-60 -26q-4 18 -14 34M30 -26q4 16 12 34", stroke="#1c1208", w=2, extra='opacity=".18"')
    lamp = p("M-74 -22h18l-4 -7h-10ZM-66.5 -28v-22", "#b98d3e", "#b98d3e", 3) + p("M-82 -48L-75 -70H-55L-48 -48Z", "#e8d6b0") + p("M-82 -48H-48", stroke="#c23b38", w=3)
    books = "".join(p(rect(-34 + (q % 2) * 3, -16 - q * 7, 34 - q * 2, 6.4), c) + p(f"M{-30 + (q % 2) * 3} {-13 - q * 7}h10", stroke="#f4eede", w=1.4) for q, c in enumerate(("#a8322c", "#2f5f8a", "#d8a83a", "#3f7a52")))
    pot = p("M18 -14Q8 -34 22 -40H40Q54 -34 44 -14Z", "#5a8ac0") + p("M18 -30q-12 -2 -9 6t12 6M44 -32q10 0 14 -12", stroke="#5a8ac0", w=4) + p("M23 -41h16", stroke="#e8eef6", w=3.4) + p(oval(31, -45, 3, 3) + oval(31, -26, 5, 5), "#f4f0e4")
    bear = (p(oval(76, -10, 13, 14), "#a8743c") + p(oval(76, -31, 11, 10) + oval(67, -39, 4.5, 4.5) + oval(85, -39, 4.5, 4.5), "#b98448") + p(oval(63, -14, 4, 8) + oval(89, -14, 4, 8) + oval(68, 0, 7, 5) + oval(84, 0, 7, 5), "#a8743c")
            + p(oval(76, -28, 5, 4) + oval(76, -9, 7, 8), "#e0bd88")
            + p("M72 -33h.1M80 -33h.1M76 -29.500h.1", stroke="#1c1208", w=2.6) + p("M70 -21l6 3l6 -3v6l-6 -3l-6 3Z", "#ff7a00"))
    disc_ = p(oval(-6, -2, 17, 7), "#1c1c22") + p(oval(-6, -2, 11, 4.4), stroke="#5a5a66", w=.9) + p(oval(-6, -2, 5, 2.2), "#ff7a00")
    radio = p("M-78 -10q0 -30 6 -34h50q6 4 6 34Z", "#8a5228") + p("M-70 -16h22v-20h-22Z", "#e6d2a4") + p("M-69 -20h20M-69 -25h20M-69 -30h20", stroke="#a8864a", w=1.6) + p(oval(-32, -28, 8, 8), "#f4ead0", "#4a2a12", 2) + p("M-32 -28l4 -5",
            stroke="#c23b38", w=1.8)
    plates = p(oval(28, -2, 18, 6), "#f6f3ea", "#5a7ec0", 1.8) + p(oval(28, -7, 15, 5), "#f6f3ea", "#5a7ec0", 1.6)
    vase = p("M66 -8Q54 -24 66 -34Q70 -40 67 -48H83Q80 -40 84 -34Q96 -24 84 -8Z", "#3f8a7a") + p("M60 -22Q75 -16 90 -22", stroke="#e8d28a", w=2.6)
    skates = p("M20 -34h13v14q14 1 16 9H20ZM52 -30h12v12q13 1 15 8H52Z", "#f4f0e6") + p("M18 -7h34M50 -6h32", stroke="#7a8490", w=2.6) + p("M23 -30l8 3M23 -25l9 3", stroke="#c23b38", w=1.4)
    return o + ((lamp + books + pot + bear), (radio + disc_ + plates + vase), (books + lamp + skates), (pot + radio + disc_ + bear))[k]


def party_boat(_on: bool) -> str:
    """The hull of a canal boat dressed for King's Day, its passengers drawn apart: the deck at y = -60, the waterline at 0. 640 long."""
    orange, deep = "#f47a14", "#b8480a"
    hull = "M-318 -64Q-300 -12 -262 4H262Q302 -10 322 -66Q0 -54 -318 -64Z"
    planks = "".join(f"M{-308 + k * 12} {-46 + k * 15}Q0 {-37 + k * 14} {310 - k * 14} {-47 + k * 15}" for k in range(3))
    tyres = "".join(f'<circle cx="{x}" cy="-28" r="13" fill="#22242a"/><circle cx="{x}" cy="-28" r="6" fill="{deep}"/>' + p(f"M{x} -42v-14", stroke="#e8dcc4", w=2) for x in (-210, -90, 40, 170))
    swags = "".join(f"M{-300 + k * 60} -61q30 20 60 {.6 if k < 5 else -.6}Z" for k in range(10))
    foam = "M-270 6Q-292 -2 -312 6T-330 10Q-280 16 -200 10T-60 11T90 10T240 11Q300 14 330 6Q290 0 262 4Z"
    shine = "".join(f"M{-230 + k * 52} {18 + (k % 3) * 7}q16 -4 32 0" for k in range(10))
    return (f'<defs>{grad("pbh", [(0, "#ffffff", .2), (.4, "#ffffff", 0), (1, "#2a0c00", .42)])}</defs>' + p(shine, stroke=orange, w=5, extra='opacity=".4"') + p(hull, orange) + p(hull, "url(#pbh)") + p(planks, stroke=deep, w=2.2)
            + p("M-284 -12Q0 -4 288 -13L262 4H-262Z", "#22304a")
            + p("M-320 -66Q0 -55 324 -68", stroke="#f6ead0", w=7) + p(swags, "#ffffff") + p(swags.replace("20 60", "11 60"), "#21468b") + tyres + p(foam, "#ffffff", extra='opacity=".75"'))


def iftar(_on: bool) -> str:
    """The table of the evening meal: dates, soup, flatbread, pastries, a brass teapot and glasses. 420 wide."""
    brass, blue, cream = "#d0a040", "#2a6f8c", "#f6eedc"
    fold = "".join(f"M{x} -92q{2 if x > 0 else -2} 18 {4 if x > 0 else -4} 32" for x in range(-180, 190, 30))
    zig = "".join(f"M{-206 + k * 20} -58l10 12l10 -12Z" for k in range(21))
    star = "".join(f"M{-196 + k * 28} -70l4 -5l4 5l-4 5Z" for k in range(15))

    def bowl(x, y, c):
        return p(f"M{x - 20} {y - 9}Q{x - 16} {y + 5} {x} {y + 6}Q{x + 16} {y + 5} {x + 20} {y - 9}Z", blue) + p(f"M{x - 17} {y - 3}Q{x} {y + 4} {x + 17} {y - 3}", stroke="#e6d28a",
                w=2) + f'<ellipse cx="{x}" cy="{y - 9}" rx="20" ry="5.4" fill="#e9f0f2"/><ellipse cx="{x}" cy="{y - 9}" rx="17" ry="4" fill="{c}"/>' + p(f"M{x - 7} {y - 10}q3 -2 6 0M{x + 3} {y - 8}q3 -2 5 0", stroke="#5a8a3a", w=1.8)

    def glass(x, y):
        return p(f"M{x - 7} {y - 25}Q{x - 3} {y - 12} {x - 6} {y}H{x + 6}Q{x + 3} {y - 12} {x + 7} {y - 25}Z", "#c8622a", extra='opacity=".9"') + p(f"M{x - 7} {y - 25}H{x + 7}M{x - 5} {y - 6}H{x + 5}", stroke=brass,
                w=1.6) + p(f"M{x - 3} {y - 22}v16", stroke="#ffffff", w=1.6, extra='opacity=".6"')
    r = Rng(5)
    dates = "".join(oval(-150 + (r() - .5) * 46, -113 - r() * 10, 6.5, 3.8) for _ in range(20))
    glints = "".join(f"M{n(-150 + (r() - .5) * 40)} {n(-116 - r() * 9)}h3" for _ in range(12))
    pastry = "".join(p(f"M{x} {y}l9 -5l9 5l-9 5Z", "#d99a3e", "#a86a1e", 1) + p(oval(x + 9, y - 1, 1.6, 1.2), "#7aa04a") for x, y in ((102, -110), (118, -111), (134, -110), (110, -117), (126, -118), (118, -124)))
    return (f'<defs>{grad("ift", [(0, "#ffffff", 0), (1, "#3a2410", .2)])}</defs>' + p("M-176 -46V0h10V-46ZM166 -46V0h10V-46Z", "#6a4528") + p("M-196 -108H196L208 -92V-58H-208V-92Z", cream) + p("M-208 -92H208V-58H-208Z", "url(#ift)")
            + p(fold, stroke="#c9b894", w=2, extra='opacity=".7"')
            + p("M-208 -80H208M-208 -60H208", stroke="#b8322a", w=2.4) + p(star, blue) + p(zig, "#b8322a") + p("M-196 -108H196L208 -92H-208Z", "#fffaf0") + p("M-60 -108H60L64 -92H-64Z", blue, extra='opacity=".85"')
            + p("M-56 -106H56L60 -94H-60Z", stroke="#e6d28a", w=1.4)
            + f'<ellipse cx="-150" cy="-108" rx="34" ry="8" fill="{brass}"/><ellipse cx="-150" cy="-110" rx="30" ry="6" fill="#8a6420"/>' + p(dates, "#5a2410") + p(glints, stroke="#c8804a", w=1.4) + bowl(-94, -100, "#c8642a")
            + bowl(74, -98, "#d08a3a")
            + '<ellipse cx="-34" cy="-103" rx="30" ry="7.5" fill="#e8b070"/><ellipse cx="-34" cy="-107" rx="28" ry="7" fill="#d9964e"/>' + p("M-52 -108l14 4M-44 -112l16 7M-34 -113l14 7M-50 -103l16 -8M-38 -101l18 -9", stroke="#a8662a", w=1.6)
            + p("M4 -102q-6 -26 10 -32h16q16 6 10 32Z", brass) + p("M8 -108q-4 -16 6 -24", stroke="#f6e0a0", w=3) + p("M10 -134h24l-6 -12h-12ZM22 -146v-7", brass, brass, 2.4)
            + p("M40 -116q16 0 18 -20M4 -126q-14 2 -8 18", stroke=brass, w=4.4) + p("M4 -114h36", stroke="#8a6420", w=2)
            + f'<ellipse cx="124" cy="-104" rx="36" ry="7" fill="#e6edf0" stroke="{blue}" stroke-width="1.6"/>' + pastry + glass(-118, -92) + glass(-6, -90) + glass(48, -90) + glass(170, -96))


def parade_truck(_on: bool) -> str:
    """The lorry of the parade, facing right: a rainbow skirt with a frill, a cab with its details. The deck at y = -120. 660 long."""
    colors = ["#e4252b", "#f58a1c", "#f7dc1e", "#2a9a48", "#2a5fd8", "#7a2a9a"]
    skirt = "".join(p(rect(-330, -118 + k * 14, 470, 14.5), c) for k, c in enumerate(colors))
    frill = "".join(p(f"M{-330 + k * 23.5} -34q11.7 20 23.5 0Z", colors[k % 6]) for k in range(20))
    folds = "".join(f"M{-306 + k * 24} -116v82" for k in range(19))

    def wheel(x):
        nuts = "".join(oval(x + 8 * math.cos(a), -24 + 8 * math.sin(a), 1.7, 1.7) for a in (math.pi * k / 3 for k in range(6)))
        return (f'<circle cx="{x}" cy="-24" r="25" fill="#1c1d22"/><circle cx="{x}" cy="-24" r="20" fill="none" stroke="#3a3c44" stroke-width="2"/><circle cx="{x}" cy="-24" r="14" fill="#c9ced6"/>'
            f'<circle cx="{x}" cy="-24" r="4.5" fill="#5b6673"/>' + p(nuts, "#5b6673"))
    cab = "M152 -30V-150Q152 -160 162 -160H236Q250 -160 258 -146L282 -100Q300 -96 304 -82L306 -30Z"
    balloons = "".join(f'<ellipse cx="{x}" cy="{y}" rx="11" ry="13" fill="{colors[k % 6]}"/>' + p(f"M{x - 5} {y - 6}q2 -4 5 -4", stroke="#ffffff", w=2.4, extra='opacity=".7"') for k,
            (x, y) in enumerate((( -326, -134), (-308, -146), (-322, -158), (128, -136), (112, -148), (130, -160))))
    return (f'<defs>{grad("ptk", [(0, "#ffffff", .28), (.35, "#ffffff", 0), (1, "#0b1424", .3)])}{grad("ptg", [(0, "#dff0fa", 1), (1, "#7fa6c2", 1)])}</defs>' + p("M-326 -34H300V-22H-326Z", "#2b2f38") + skirt
            + p(folds, stroke="#000000", w=2, extra='opacity=".14"')
            + p("M-330 -118H140V-34H-330Z", "url(#ptk)") + frill + p("M-334 -124H144V-114H-334Z", "#f4f0e6") + p("".join(f"M{-326 + k * 20} -119h.1" for k in range(24)), stroke="#ffd94a", w=5) + p(cab, "#f2f4f8") + p(cab, "url(#ptk)")
            + p("M206 -146H234Q242 -146 247 -137L264 -102H206Z", "url(#ptg)") + p("M166 -146H198V-102H166Z", "url(#ptg)") + p("M172 -106L190 -142M216 -106L234 -140", stroke="#ffffff", w=5, extra='opacity=".5"')
            + p("M202 -156V-34M154 -96H282M208 -82h12", stroke="#9aa4b2", w=2)
            + p("M262 -126h14v20h-9Z", "#2b2f38") + p("M288 -80h16v14h-14Z", "#ffe9a6", "#9aa4b2", 1.6) + p("M292 -44H312v12H292Z", "#3a404c") + p("M270 -60h34M270 -54h34M271 -48h34", stroke="#7a8494", w=2.4)
            + p("M176 -62c-12 -8 -10 -18 -4 -18q4 0 4 5q0 -5 4 -5c6 0 8 10 -4 18Z", "#e4508a") + balloons
            + wheel(-262) + wheel(-204) + wheel(60) + wheel(238))


# ----------------------------------------------------------------------------- animals, flowers, stone
def sheep(_on: bool) -> str:
    """A sheep grazing, its head to the right. 130 wide."""
    r, wool, shade, light = Rng(77), [], [], []
    for _ in range(120):
        a, q = r() * 6.283, math.sqrt(r())
        x, y = -8 + math.cos(a) * q * 44, -50 + math.sin(a) * q * 22
        (shade if y > -42 else wool if r() < .62 else light).append(f"M{n(x)} {n(y)}h0")
    return (p("M-36 -30L-38 0M-22 -28L-20 0M14 -28L12 0M28 -30L31 0", stroke="#2b2622", w=7) + p("M-52 -52q-14 4 -12 18q8 2 12 -8Z", "#e6dfd0") + p("M-50 -50Q-48 -76 -8 -76Q36 -76 38 -48Q38 -24 -6 -26Q-50 -24 -50 -50Z", "#d8d0be")
            + p("".join(shade), stroke="#b9b09c", w=15) + p("".join(wool), stroke="#e9e3d4", w=14) + p("".join(light), stroke="#fbf8f0", w=10) + p("M30 -58Q44 -62 54 -46Q64 -26 62 -14Q56 -6 48 -12Q36 -26 30 -40Z", "#2b2622")
            + p("M36 -56Q26 -60 20 -50Q28 -44 38 -48ZM50 -52Q60 -58 66 -50Q60 -44 52 -46Z", "#3a332e") + p("M52 -38h.1", stroke="#f4eee0", w=4) + p("M34 -62h0M42 -60h0M27 -60h0", stroke="#fbf8f0", w=11)
            + p("M54 -12q4 2 7 -2", stroke="#6a5e54", w=1.6))


def fountain(_on: bool) -> str:
    """A courtyard fountain in zellige: an eight-sided basin, a fluted column, a marble cup; the jets are drawn apart. 200 wide."""
    marble, vein, blue, gold = "#f3ead8", "#c9b894", "#23708c", "#d8a83a"
    tiles = "".join(f"M{-88 + k * 16} -22l8 -9l8 9l-8 9Z" for k in range(11))
    dots = "".join(f"M{-80 + k * 16} -22h.1" for k in range(11))
    return (f'<defs>{grad("fnt", ROUND, True)}</defs>' + p("M-104 0H104V-7H-104Z", vein) + p("M-98 -7L-92 -40H92L98 -7Z", marble) + p(tiles, blue) + p(dots, stroke=gold, w=5) + p("M-98 -7L-92 -40H92L98 -7Z", "url(#fnt)")
            + p("M-60 -40L-63 -7M60 -40L63 -7", stroke=vein, w=2)
            + '<ellipse cx="0" cy="-44" rx="100" ry="13" fill="#f8f1e2"/><ellipse cx="0" cy="-45" rx="88" ry="9.5" fill="#3f9cb4"/>' + p("M-70 -46q20 -4 40 0M10 -42q24 4 50 -1M-30 -50q16 -3 34 0", stroke="#d2f0f6", w=2)
            + p("M-9 -44L-6 -88H6L9 -44Z", marble) + p("M-3 -46L-2 -86M3 -46L2 -86", stroke=vein, w=1.4) + p("M-12 -48h24v7h-24Z", vein) + p("M-34 -96Q-22 -78 -7 -84H7Q22 -78 34 -96Z", marble)
            + p("M-34 -96Q-22 -78 -7 -84H7Q22 -78 34 -96Z", "url(#fnt)")
            + '<ellipse cx="0" cy="-96" rx="35" ry="6" fill="#f8f1e2"/><ellipse cx="0" cy="-96.5" rx="28" ry="4" fill="#5ab4c8"/>' + p("M-4 -96L-2 -110H2L4 -96Z", gold) + p(oval(0, -112, 4, 4), gold))


def tulip_tub(_on: bool) -> str:
    """A tub of orange tulips: staves and hoops, crowded leaves, flowers at every stage. 170 wide."""
    r, stems, leaves, back, front, fold, lit = Rng(91), [], [], [], [], [], []
    for k in range(26):
        x = -66 + (k * 53 % 26) * 5.3 + r() * 4
        y, lean = -92 - r() * 34 + abs(x) * .16, x * .14 + (r() - .5) * 8
        stems.append(f"M{n(x * .9)} -44Q{n(x)} {n((y - 44) / 2)} {n(x + lean)} {n(y)}")
        if k % 2:
            leaves.append(f"M{n(x)} -44Q{n(x - 14)} -76 {n(x - 10 + lean)} {n(y + 22)}Q{n(x + 4)} -74 {n(x + 7)} -44Z")
        X = x + lean
        (back if k < 11 else front).append(f"M{n(X - 7)} {n(y - 13)}Q{n(X - 9)} {n(y + 3)} {n(X)} {n(y + 4)}Q{n(X + 9)} {n(y + 3)} {n(X + 7)} {n(y - 13)}L{n(X + 3)} {n(y - 8)}L{n(X)} {n(y - 16)}L{n(X - 3)} {n(y - 8)}Z")
        fold.append(f"M{n(X - 3)} {n(y - 8)}Q{n(X - 4)} {n(y)} {n(X)} {n(y + 3)}Q{n(X + 4)} {n(y)} {n(X + 3)} {n(y - 8)}")
        lit.append(f"M{n(X - 5.5)} {n(y - 9)}Q{n(X - 6)} {n(y - 2)} {n(X - 3)} {n(y + 1)}")
    staves = "".join(f"M{n(-72 + k * 14.4)} -44L{n(-64 + k * 12.8)} 0" for k in range(1, 10))
    return (f'<defs>{grad("tub", ROUND, True)}</defs>' + p("M-74 -46Q0 -30 74 -46V-52H-74Z", "#3a2418") + p("".join(stems), stroke="#4f8f3c", w=3.4) + p("".join(back), "#d85f08") + p("".join(leaves), "#3f7f3a")
            + p("".join(front), "#ff8a1a") + p("".join(fold), stroke="#c24e04", w=1.4) + p("".join(lit), stroke="#ffc684", w=2) + p("M-76 -46H76L66 0H-66Z", "#9a6636") + p(staves, stroke="#5e3a1a", w=2) + p("M-76 -46H76L66 0H-66Z", "url(#tub)")
            + p("M-75 -36Q0 -30 75 -36M-69 -10Q0 -4 69 -10", stroke="#3a3c44", w=5) + p("M-78 -48H78", stroke="#c08a50", w=6))


def flower_stall(_on: bool) -> str:
    """The May Day stall: a planked counter with a slate, a green and white awning; the pots are drawn apart, the counter at y = -108. 300 wide."""
    green, cream, wood = "#2f7d46", "#f8f5ea", "#a8703a"
    r = Rng(29)
    stripes = "".join(f"M{-150 + k * 30} -262L{-162 + k * 32.4:.0f} -222h16.2L{-135 + k * 30} -262Z" for k in range(10))
    grain = "".join(f"M{n(-136 + r() * 250)} {n(-90 + r() * 82)}h{n(10 + r() * 22)}" for _ in range(30))

    def bunch(x):
        return (p(f"M{x - 12} -178l12 26l12 -26Z", "#f4ead4") + p("".join(f"M{x + q} -178q{q * .5} -14 {q * 1.3} -24" for q in (-8, -3, 3, 8)), stroke="#3f8a44", w=4)
            + p("".join(f"M{n(x - 12 + r() * 24)} {n(-196 + r() * 14)}h0" for _ in range(12)), stroke="#ffffff", w=5) + p(f"M{x - 7} -164h14", stroke="#d8405e", w=3.4)
                       + p(f"M{x} -206v-16", stroke="#c9b48a", w=1.6))

    return (f'<defs>{grad("fsa", [(0, "#ffffff", .25), (.6, "#ffffff", 0), (1, "#0b2410", .28)])}</defs>' + p("M-140 -222h9V0h-9ZM131 -222h9V0h-9Z", "#7a4c24") + p("M-134 -206H134", stroke="#7a4c24", w=5)
            + "".join(bunch(x) for x in (-96, -48, 0, 48, 96)) + p("M-150 -108H150V-96H-150Z", "#c8925a")
            + p("M-140 -96H140V0H-140Z", wood) + p("M-140 -72H140M-140 -48H140M-140 -24H140", stroke="#6a4020", w=2) + p(grain, stroke="#7e5028", w=1.4, extra='opacity=".6"')
            + p("M-140 -96H140V-84H-140Z", "#1c1008", extra='opacity=".25"') + p("M-52 -78H52V-16H-52Z", "#2f3a36", "#7a4c24", 6)
            + p("M-28 -30q-2 -26 6 -38q6 16 0 38M-22 -58q14 -2 18 10", stroke="#8fc48a", w=2.6) + p("M-8 -54h0M-3 -49h0M0 -43h0", stroke="#ffffff", w=6) + p("M12 -58q6 -6 12 0t12 0M12 -44h26M12 -32h20", stroke="#f4f0e4", w=2.4)
            + p("M-150 -262H150L162 -222H-162Z", cream) + p(stripes, green) + p("M-162 -222" + "q8.1 15 16.2 0" * 20 + "Z", cream) + p("".join(f"M{-162 + k * 32.4:.0f} -222q8.1 15 16.2 0Z" for k in range(10)), green)
            + p("M-150 -262H150L162 -222H-162Z", "url(#fsa)") + p("M-152 -264H152v6H-152Z", "#8a5a2a"))


def yule_goat(_on: bool) -> str:
    """A Yule goat of plaited straw bound with red ribbon, facing right. 190 high."""
    straw, dark, pale, red = "#dcb560", "#a87c2c", "#f4dc98", "#c4242c"
    r = Rng(43)
    leg = lambda x, q: p(f"M{x} -78L{x + q} 0", stroke=straw, w=13) + p(f"M{x - 3} -76L{x + q - 3} -2M{x + 3} -76L{x + q + 3} -2", stroke=dark, w=1.4) + p(f"M{x + q * .75 - 7:.0f} -20h14M{x + q * .25 - 7:.0f} -58h14", stroke=red, w=5)  # noqa: E731
    strands = "".join(f"M{n(-62 + r() * 18)} {n(-110 + k * 5)}q{n(50 + r() * 20)} {n(4 - r() * 8)} {n(104 + r() * 12)} {n(-r() * 5)}" for k in range(8))
    return (p("M-66 -104q-14 -10 -10 -24q10 4 16 20Z", straw, dark, 1.4) + leg(-52, -6) + leg(-34, 3) + leg(34, -4) + leg(50, 5) + p("M-66 -112Q-68 -72 -52 -70H54Q68 -72 62 -104Q50 -118 0 -114T-66 -112Z", straw)
            + p(strands, stroke=dark, w=1.5) + p(strands, stroke=pale, w=1.5, extra='transform="translate(0 2.4)"')
            + p("M-40 -114q-5 22 0 44M0 -114q5 22 0 44M36 -113q-5 22 0 43", stroke=red, w=6) + p("M40 -108L62 -158L84 -146L66 -90Z", straw) + p("M48 -106L68 -152M56 -100L76 -148M62 -94L81 -146", stroke=dark, w=1.5)
            + p("M44 -122l28 12", stroke=red, w=6)
            + p("M58 -160Q72 -174 90 -160L112 -140Q112 -130 102 -130L76 -138Q60 -144 58 -160Z", straw) + p("M66 -160L104 -136M72 -164L110 -140", stroke=dark, w=1.4) + p("M84 -134q0 14 -4 24M90 -132q2 12 -1 20", stroke=straw, w=3.4)
            + p("M84 -153h.1", stroke="#2a1c10", w=4.6)
            + p("M66 -164C54 -204 20 -210 6 -186C2 -178 10 -172 16 -178M74 -166C68 -216 28 -226 10 -204", stroke=straw, w=8)
            + p("M66 -164C54 -204 20 -210 6 -186M74 -166C68 -216 28 -226 10 -204", stroke=dark, w=1.6, extra='stroke-dasharray="3 5"') + p("M52 -188l8 -5M58 -198l9 -5M20 -199l3 9", stroke=red, w=4.6)
            + p("M56 -114q-16 -6 -18 6q10 4 18 -6q14 6 12 -6q-8 -4 -12 6ZM56 -112l-7 18M56 -112l6 16", red, red, 2))


def country_church(on: bool) -> str:
    """A whitewashed Swedish church in the snow: a shingled spire, a clock, tall windows. 330 wide, 480 high; the tower stands on x = 0."""
    wall, shade, slate, stone, glass = "#f6f3ea", "#cfd3dc", "#3f4654", "#b9b4aa", "#ffe08a" if on else "#6b8297"

    def tall(x, y, w, h):
        return (p(f"M{x - w - 4} {y + 3}V{y - h}Q{x} {y - h - w * 1.9} {x + w + 4} {y - h}V{y + 3}Z", stone) + p(f"M{x - w} {y}V{y - h}Q{x} {y - h - w * 1.6} {x + w} {y - h}V{y}Z", glass)
                + p(f"M{x} {y}V{n(y - h - w * .8)}M{x - w} {y - h * .33:.0f}h{2 * w}M{x - w} {y - h * .67:.0f}h{2 * w}", stroke=wall, w=2.2) + p(f"M{x - w - 6} {y + 3}q{w + 6} -7 {2 * w + 12} 0v4h{-2 * w - 12}Z", "#ffffff"))
    shingle = "".join(f"M{n(-46 + k * 3.4 + (k * k) * .06)} {-292 - k * 13}H{n(46 - k * 3.4 - (k * k) * .06)}" for k in range(11))
    tiles = "".join(f"M{n(44 + k * 4)} {-146 - k * 8}H{n(292 - k * 5)}" for k in range(8))
    return (f'<defs>{grad("chw", [(0, "#0b1424", .02), (.6, "#0b1424", 0), (1, "#0b1424", .24)], True)}</defs>' + p("M36 -146H286V0H36Z", wall) + p("M36 -146H286V0H36Z", "url(#chw)") + p("M36 -12H286V0H36Z", stone)
            + "".join(tall(x, -36, 13, 58) for x in (84, 144, 204, 256))
            + p("M34 -142L78 -214H250L300 -142Z", slate) + p(tiles, stroke="#2b313c", w=1.6)
            + p("M30 -146L76 -222Q160 -230 252 -222L304 -146q-14 6 -24 -3q-14 9 -30 0q-16 10 -34 0q-18 9 -36 0q-18 10 -38 0q-16 9 -34 0q-18 9 -34 0q-20 8 -44 3Z", "#ffffff") + p("M50 -152L84 -210Q160 -216 246 -210L284 -152", stroke="#dfe7f2", w=5)
            + p("M-42 0V-284H42V0Z", wall) + p("M14 0V-284H42V0Z", shade, extra='opacity=".75"') + p("M-46 0h92v-14h-92Z", stone) + p("M-46 -176h92v7h-92ZM-48 -288h96v9h-96Z", stone) + tall(-6, -196, 11, 34) + tall(-6, -116, 11, 34)
            + p("M-26 0V-58Q-6 -84 14 -58V0Z", stone) + p("M-19 0V-56Q-6 -74 7 -56V0Z", "#6a4226") + p("M-6 -66V0M-19 -40h26M-19 -16h26", stroke="#3e2412", w=2)
            + '<circle cx="-6" cy="-258" r="16" fill="#fbf8f0" stroke="#c8a14a" stroke-width="3"/>' + p("M-6 -258v-10M-6 -258l7 4M-6 -270v1M-6 -246v1M-18 -258h1M6 -258h1", stroke="#2b313c", w=2.2)
            + p("M-52 -286Q-24 -306 -14 -360L0 -452L14 -360Q24 -306 52 -286Z", slate) + p(shingle, stroke="#2b313c", w=1.6, extra='clip-path="url(#chs)"')
            + '<clipPath id="chs"><path d="M-52 -286Q-24 -306 -14 -360L0 -452L14 -360Q24 -306 52 -286Z"/></clipPath>'
            + p("M-54 -284Q-26 -304 -16 -360L0 -452Q-4 -380 -8 -344Q-16 -300 -30 -286Z", "#ffffff") + p("M0 -450v-30M-9 -470h18", stroke="#d0a850", w=4) + p("M-60 2Q-30 -12 0 1T60 1Z", "#ffffff"))


def copper_pans(_on: bool) -> str:
    """Three copper pans hanging from an iron rail. 250 wide; the rail is at y = 0."""
    o = p("M-118 0H118M-104 0v-14M104 0v-14", stroke="#6a6e7a", w=6)
    for x, w in ((-76, 38), (4, 32), (76, 26)):
        y = 62 + w
        o += (p(f"M{x} 0q8 2 6 10t-7 6", stroke="#6a6e7a", w=3) + p(f"M{x - 4} 16h8L{x + 6} {y - w + 4}h-12Z", "#8a4a22") + p(f"M{x} 24v26", stroke="#d89a68", w=2)
                + f'<circle cx="{x}" cy="{y}" r="{w}" fill="#a8562a"/><circle cx="{x}" cy="{y}" r="{w - 4}" fill="#d07c42"/><circle cx="{x}" cy="{y}" r="{w - 9}" fill="#bd6834"/>'
              + p(f"M{x - w * .55:.0f} {y + w * .2:.0f}A{w * .62:.0f} {w * .62:.0f} 0 0 1 {x + w * .1:.0f} {y - w * .58:.0f}", stroke="#f8d0a4", w=5)
              + p(f"M{x - w * .2:.0f} {y + w * .6:.0f}A{w * .62:.0f} {w * .62:.0f} 0 0 0 {x + w * .58:.0f} {y + w * .16:.0f}", stroke="#8a4420", w=3) + p(f"M{x - 3} {y - w + 2}h.1M{x + 3} {y - w + 2}h.1", stroke="#f0c090", w=3))
    return o


# ----------------------------------------------------------------------------- carnival, the altar, the wedding
def ruffle(x: float, y: float, r: float, k: int = 9, turn: float = 0) -> str:
    """The frilled outline of a flower head: k small lobes around a circle."""
    pts = [(x + r * math.cos(turn + a * math.tau / k), y + r * math.sin(turn + a * math.tau / k)) for a in range(k)]
    c = n(r * .42)
    return f"M{n(pts[-1][0])} {n(pts[-1][1])}" + "".join(f"A{c} {c} 0 0 1 {n(a)} {n(b)}" for a, b in pts) + "Z"


def marigolds(spots) -> str:
    """Marigolds at (x, y, radius): three rows of frilled petals, lit from above."""
    spots = list(spots)
    return (p("".join(ruffle(x, y, r, 10) for x, y, r in spots), "#d8640c") + p("".join(ruffle(x - r * .06, y - r * .12, r * .74, 8, .3) for x, y, r in spots), "#f08c14")
            + p("".join(ruffle(x - r * .1, y - r * .22, r * .44, 6, .1) for x, y, r in spots), "#fbb62e") + p("".join(ruffle(x - r * .1, y - r * .2, r * .16, 5) for x, y, r in spots), "#c8640c"))


def carnival_king() -> str:
    """The papier-mâché king, from the chest up: his chest at y = 0, his crown 330 above."""
    r = Rng(5)
    gold, ink = "#d8a02c", "#6a3a20"
    curls = "".join(oval(sx * (92 - k * 3), -196 + k * 21, 17, 15) for sx in (-1, 1) for k in range(7))
    curl_lines = "".join(f"M{sx * (84 - k * 3)} {-198 + k * 21}q{sx * 10} -8 {sx * 16} 2q0 9 {-sx * 9} 8" for sx in (-1, 1) for k in range(7))
    ermine = "".join(f"M{x} {n(-34 + abs(x) * .12 + r() * 10)}l3 11l-3 3l-3 -3Z" for x in range(-90, 91, 18))
    ruff = "".join(f"M{x} {n(-56 + abs(x) * .1)}q-10 16 -2 34h14q9 -18 -2 -34Z" for x in range(-88, 78, 14))
    return (f'<defs>{grad("kgf", [(0, "#8a3a1a", .5), (.2, "#c86a3a", .1), (.42, "#fff2dc", .4), (.75, "#c86a3a", .12), (1, "#7a2e14", .55)], True)}'
            f'{grad("kgg", [(0, "#8a5a10", .7), (.35, "#fff2b0", .7), (.6, "#fff2b0", 0), (1, "#7a4a08", .7)], True)}'
            f'{grad("kgm", [(0, "#ffffff", .16), (1, "#2a0410", .5)])}</defs>'
            # the mantle, its ermine collar, the pleated ruff
            + p("M-170 0Q-164 -54 -104 -64H104Q164 -54 170 0Z", "#a81e34") + p("M-170 0Q-164 -54 -104 -64H104Q164 -54 170 0Z", "url(#kgm)")
            + p("M-140 -4q4 -30 20 -44M140 -4q-4 -30 -20 -44M-156 -2q0 -20 10 -34M156 -2q0 -20 -10 -34", stroke="#6e0e20", w=3)
            + p("M-128 0Q-120 -52 -80 -60H80Q120 -52 128 0Z", "#f6f1e6") + p(ermine, "#2a2228") + p(ruff, "#ffffff", "#c9c6d2", 2) + p("M-88 -50Q0 -30 88 -50", stroke="#e2c060", w=3)
            # the head: hair, ears, face built of pasted paper
            + p(curls, "#7a3e1c") + p(curl_lines, stroke="#b06a34", w=3.4) + p("M-88 -150C-92 -236 -54 -262 0 -262S92 -236 88 -150C86 -92 56 -46 0 -46S-86 -92 -88 -150Z", "#f0b48a")
            + p("M-88 -150C-92 -236 -54 -262 0 -262S92 -236 88 -150C86 -92 56 -46 0 -46S-86 -92 -88 -150Z", "url(#kgf)")
            + p("M-70 -206l34 -10M-26 -222l44 4M34 -216l32 12M-78 -176l16 6M60 -170l18 -6M-50 -78l22 10M28 -66l24 -14", stroke="#a85a34", w=1.4, extra='opacity=".45"')
            + p(oval(-54, -122, 22, 17) + oval(54, -122, 22, 17), "#e04a48", extra='opacity=".42"') + p(oval(-60, -128, 7, 4) + oval(48, -128, 7, 4), "#ffffff", extra='opacity=".45"')
            # eyes under heavy lids, brows
            + p("M-56 -168Q-36 -192 -14 -166Q-34 -150 -56 -168ZM56 -168Q36 -192 14 -166Q34 -150 56 -168Z", "#ffffff", ink, 3)
            + '<circle cx="-32" cy="-168" r="10" fill="#2f6fa8"/><circle cx="36" cy="-168" r="10" fill="#2f6fa8"/><circle cx="-32" cy="-168" r="5" fill="#101820"/><circle cx="36" cy="-168" r="5" fill="#101820"/>'
            + p("M-37 -172h.1M31 -172h.1", stroke="#ffffff", w=6) + p("M-58 -168Q-36 -198 -12 -166Q-34 -182 -58 -168ZM58 -168Q36 -198 12 -166Q34 -182 58 -168Z", "#d88a62")
            + p("M-64 -190Q-44 -216 -12 -196Q-40 -204 -64 -190ZM64 -194Q44 -222 12 -200Q40 -208 64 -194Z", "#6a3214", "#6a3214", 5)
            # nose, moustache with curled ends, laughing mouth, pointed beard
            + p("M-12 -170Q-10 -146 -24 -132Q-26 -112 -8 -114Q0 -106 10 -114Q26 -112 24 -132Q10 -146 12 -170Z", "#e89a72") + p("M-20 -128q-2 10 8 10M20 -128q2 10 -8 10", stroke="#a8502c", w=3)
            + p(oval(-4, -134, 7, 9), "#ffe2c4", extra='opacity=".7"')
            + p("M-42 -94Q0 -78 42 -94Q34 -56 0 -56T-42 -94Z", "#6a1418") + p("M-37 -92Q0 -78 37 -92L32 -80Q0 -70 -32 -80Z", "#fffaf0") + p("M-18 -89v14M0 -87v14M18 -89v14", stroke="#cfc6b8", w=1.6)
            + p("M-20 -62Q0 -74 20 -62Q0 -54 -20 -62Z", "#d8545a")
            + p("M0 -106Q-26 -118 -48 -98Q-66 -86 -78 -102Q-82 -114 -70 -116Q-92 -122 -92 -102Q-84 -76 -46 -84Q-16 -88 0 -98Q16 -88 46 -84Q84 -76 92 -102Q92 -122 70 -116Q82 -114 78 -102Q66 -86 48 -98Q26 -118 0 -106Z", "#7a3e1c")
            + p("M-8 -102Q-32 -108 -50 -92Q-68 -82 -82 -94M8 -102Q32 -108 50 -92Q68 -82 82 -94", stroke="#b8743c", w=3) + p("M-20 -50Q0 -44 20 -50Q16 -20 0 -8Q-16 -20 -20 -50Z", "#7a3e1c")
            + p("M-9 -44q0 18 8 28M8 -44q0 14 -4 24", stroke="#b8743c", w=2.6)
            # the crown: velvet cap, band of jewels, five fleurons
            + p("M-78 -240Q-70 -300 0 -306T78 -240Z", "#8e1a3a") + p("M-40 -250q4 -34 24 -48M40 -250q-4 -34 -24 -48", stroke="#5e0c24", w=4)
            + p("M-84 -232L-92 -300L-62 -268L-46 -318L-22 -272L0 -334L22 -272L46 -318L62 -268L92 -300L84 -232Q0 -254 -84 -232Z", gold)
            + p("M-84 -232L-92 -300L-62 -268L-46 -318L-22 -272L0 -334L22 -272L46 -318L62 -268L92 -300L84 -232Q0 -254 -84 -232Z", "url(#kgg)")
            + p("M-86 -230Q0 -254 86 -230L87 -248Q0 -272 -87 -248Z", "#f2cc5a", "#8a5a10", 2) + p(oval(-92, -304, 7, 7) + oval(-46, -322, 7, 7) + oval(0, -338, 8, 8) + oval(46, -322, 7, 7) + oval(92, -304, 7, 7), "#fff2c0", "#8a5a10", 2)
            + p(oval(-56, -247, 8, 6) + oval(56, -247, 8, 6), "#1f8a4c", "#8a5a10", 2) + p("M-10 -252L0 -262L10 -252L0 -242Z", "#c81e34", "#8a5a10", 2) + p(oval(-29, -252, 5, 4) + oval(29, -252, 5, 4), "#2a6ac8", "#8a5a10", 2)
            + p("M-58 -249h.1M54 -249h.1M-3 -255h.1", stroke="#ffffff", w=3))


def carnival_float(_on: bool) -> str:
    """The king's float: a gilded platform draped with swags, on wheels. 600 wide, its wheels on y = 0."""
    gold, cols = "#d8a02c", ("#d83a72", "#f2b12a", "#2f86d8", "#3da858", "#8450c8")
    swags = folds = tassels = ""
    for k in range(8):
        x = -300 + k * 75
        d = f"M{x} -116H{x + 75}Q{x + 68} -62 {x + 37.5} -58T{x} -116Z"
        swags += p(d, cols[k % 5])
        folds += f"M{x + 8} -112Q{x + 16} -74 {x + 38} -68M{x + 20} -114Q{x + 26} -88 {x + 40} -82M{x + 67} -112Q{x + 60} -78 {x + 42} -70M{x + 55} -114Q{x + 52} -92 {x + 43} -86"
        tassels += f"M{x - 4} -110h8l3 40l-3 -4l-4 6l-4 -6l-3 4Z"
    wheels = ""
    for x in (-206, 206):
        spokes = "".join(f"M{x} -36l{n(24 * math.cos(a * math.pi / 5))} {n(24 * math.sin(a * math.pi / 5))}" for a in range(10))
        wheels += (f'<circle cx="{x}" cy="-36" r="35" fill="#2a2326"/><circle cx="{x}" cy="-36" r="28" fill="#8e1a2e"/><circle cx="{x}" cy="-36" r="22" fill="#3a1016"/>' + p(spokes, stroke=gold, w=5)
                   + f'<circle cx="{x}" cy="-36" r="9" fill="{gold}"/><circle cx="{x - 2}" cy="-39" r="4" fill="#fff2b8"/>')
    r = Rng(12)
    flowers = [(x + r() * 6, -146 - r() * 9, 9 + r() * 4, r.pick(("#f04a7a", "#ffffff", "#f8c23a", "#e8602a", "#a86ae0"))) for x in range(-292, 296, 17) if abs(x) > 150]
    leaves = "".join(f"M{n(x)} {n(y + 6)}q-16 -4 -18 -16q14 2 18 16q4 -14 17 -17q-2 13 -17 17Z" for x, y, _r, _c in flowers)
    columns = ""
    for x in (-226, 226):
        stripe = "".join(f"M{x - 9} {y}L{x + 9} {y - 16}V{y - 4}L{x - 9} {y + 12}Z" for y in range(-160, -330, -26))
        columns += (p(rect(x - 9, -344, 18, 200), "#fbf4e4") + p(stripe, "#d83a72") + p(rect(x - 9, -344, 5, 200), "#ffffff", extra='opacity=".4"') + p(rect(x + 4, -344, 5, 200), "#3a1020", extra='opacity=".25"')
                    + p(f"M{x - 16} -344h32l-5 -10h-22ZM{x - 15} -144h30v-12h-30Z", gold) + p(oval(x, -370, 17, 17), gold) + p(oval(x - 5, -376, 6, 5), "#fff2b8")
                    + p(f"M{x} -386q-26 -34 -4 -66q8 34 4 66M{x} -386q26 -30 34 -50q-26 6 -34 50M{x} -386q-30 -24 -40 -38q30 -2 40 38", "#8450c8")
                    + p(f"M{x} -388q-10 -30 -3 -54M{x} -388q12 -24 26 -38M{x} -388q-14 -20 -30 -30", stroke="#d8baf4", w=2))
    def mask(x, tone, sad):
        mouth = f"M{x - 15} -66q15 -15 30 0q-15 -6 -30 0Z" if sad else f"M{x - 17} -76q17 22 34 0q-17 8 -34 0Z"
        return (p(f"M{x - 29} -112Q{x} -100 {x + 29} -112Q{x + 34} -60 {x} -42Q{x - 34} -60 {x - 29} -112Z", tone, "#8a5a10", 2.4)
            + p(f"M{x + 4} -103Q{x + 20} -104 {x + 29} -112Q{x + 34} -60 {x} -42Q{x + 22} -66 {x + 4} -103Z", "#5a3408", extra='opacity=".22"')
                + p(f"M{x - 20} -90q8 -9 15 0q-8 6 -15 0ZM{x + 5} -90q8 -9 15 0q-8 6 -15 0Z" + mouth, "#2a1410")
                + p(f"M{x - 21} {-98 if sad else -101}q8 -6 16 {-3 if sad else 2}M{x + 21} {-98 if sad else -101}q-8 -6 -16 {-3 if sad else 2}", stroke="#8a5a10", w=2.4))
    return (f'<defs>{grad("cfl", [(0, "#ffffff", .22), (.4, "#ffffff", 0), (1, "#0a0420", .42)])}</defs>' + p("M-300 -4H300Q240 8 0 8T-300 -4Z", "#120c18", extra='opacity=".28"') + p("M-290 -60H290V-22H-290Z", "#241830") + wheels
            + p("M-300 -116H300V-52H-300Z", "#2c3f94") + p("M-300 -116H300V-52H-300Z", "url(#cfl)") + swags + p(folds, stroke="#1c0a2c", w=2.4, extra='opacity=".26"')
            + p("".join(f"M{-300 + k * 75} -116Q{-293 + k * 75} -62 {-262.5 + k * 75} -58T{-225 + k * 75} -116" for k in range(8)), stroke="#f2cc5a", w=4) + p(tassels, "#f2cc5a", "#a87414", 1.4)
            + p("M-304 -56H304V-44H-304Z", gold) + p("M-304 -54H304", stroke="#fff0b0", w=2.4) + p("".join(f"M{x} -50h.1" for x in range(-294, 300, 14)), stroke="#fff6c8", w=6)
            + p("M-306 -136H306V-114H-306Z", gold) + p("M-306 -134H306", stroke="#fff0b0", w=3) + p("".join(f"M{x} -118q7 -14 14 0" for x in range(-304, 296, 15)), stroke="#8a5a10", w=2.4) + p("M-306 -114H306", stroke="#8a5a10", w=2)
            + mask(-52, "#f6e2a8", False) + mask(52, "#d8dcea", True) + columns
            # the garland between the columns, then the king behind a bank of flowers
            + p("M-226 -330Q0 -262 226 -330", stroke="#2f7a3c", w=9) + f'<g transform="translate(0 -134) scale(.98)">{carnival_king()}</g>'
            + p("M-196 -134Q-190 -164 -150 -160Q-100 -146 0 -148T150 -160Q190 -164 196 -134Z", "#2f7a3c") + p(leaves, "#2f7a3c") + "".join(p(ruffle(x, y, q, 8), c) for x, y, q, c in flowers)
            + "".join(p(ruffle(x, -148 - (k % 3) * 5, 12, 9), ("#ffffff", "#f04a7a", "#f8c23a")[k % 3]) for k, x in enumerate(range(-180, 184, 20)))
            + p("".join(f"M{n(x)} {n(y)}h.1" for x, y, _q, _c in flowers) + "".join(f"M{x} {-148 - (k % 3) * 5}h.1" for k, x in enumerate(range(-180, 184, 20))), stroke="#f2b12a", w=7))


def sugar_skull(x: float, y: float, s: float, a: str, b: str) -> str:
    """A calavera of sugar decorated with icing, its jaw on y; 40 high at scale 1."""
    petals = "".join(ruffle(ex, -21, 7.2, 8) for ex in (-8, 8))
    return (f'<g transform="translate({x} {y}) scale({s})">' + p("M-18 -24C-19 -42 -9 -48 0 -48S19 -42 18 -24Q18 -14 11 -12V-2Q0 2 -11 -2V-12Q-18 -14 -18 -24Z", "#fdfaf2", "#cfc6b4", 1)
            + p("M8 -46Q19 -40 18 -24Q18 -14 11 -12V-2Q5 0 3 0Q10 -14 11 -26T8 -46Z", "#8a7a9a", extra='opacity=".22"') + p(petals, a) + '<circle cx="-8" cy="-21" r="4.4" fill="#1c1420"/><circle cx="8" cy="-21" r="4.4" fill="#1c1420"/>'
            + p("M0 -15l-3 6q3 1 3 -1q0 2 3 1Z", "#1c1420") + p("M-8 -5H8M-5 -8v6M-1.7 -8v6M1.7 -8v6M5 -8v6", stroke="#4a3a4a", w=1.1) + p(ruffle(0, -37, 4.4, 6), b) + p("M0 -37h.1", stroke="#fff2a0", w=3)
            + p("M-6 -39q-5 0 -7 5M6 -39q5 0 7 5M-14 -14q2 3 5 2M14 -14q-2 3 -5 2", stroke=a, w=1.6) + p("M-12 -36h.1M12 -36h.1M-15 -30h.1M15 -30h.1M0 -29h.1", stroke=b, w=2.4) + "</g>")


def ofrenda(_on: bool) -> str:
    """The altar of the Day of the Dead: three tiers of embroidered cloth under an arch of marigolds, with
    portraits, sugar skulls, bread, fruit and a jug of water. 520 wide; the foot of the cloth is on y = 0."""
    r = Rng(21)

    def tier(x, y, w, h, tone, deep, lace, i):
        k = round(w / 26)
        st = w / k
        folds = "".join(f"M{n(x + (j + .3) * st)} {y + 4}q{n(-3 + r() * 6)} {n(h * .5)} {n(-5 + r() * 4)} {h - 8}h{n(6 + r() * 5)}q{n(-2 + r() * 5)} {n(-h * .5)} 1 {8 - h}Z" for j in range(k))
        hem = f"M{x} {y + h - 20}H{x + w}V{y + h - 6}" + f"q{n(-st / 4)} 12 {n(-st / 2)} 0" * (2 * k) + "Z"
        cut = "".join(f"M{n(x + (j + .5) * st / 2)} {y + h - 13}l4 5l-4 5l-4 -5Z" for j in range(2 * k))
        stitch = "".join(ruffle(x + (j + .5) * st * 2, y + h - 34, 8, 6) for j in range(k // 2))
        vine = "".join(f"M{n(x + (j + .5) * st * 2 + 11)} {y + h - 34}q{n(st - 11)} -12 {n(2 * st - 22)} 0" for j in range(k // 2 - 1))
        return (f'<defs>{grad(f"oft{i}", [(0, "#ffffff", .14), (.3, "#ffffff", 0), (1, "#14041c", .3)])}</defs>' + p(rect(x, y, w, h - 6), tone) + p(folds, deep, extra='opacity=".45"') + p(rect(x, y, w, h - 6), f"url(#oft{i})")
            + p(vine, stroke="#4a9a4a", w=2.6)
                + p(stitch, lace[1]) + p("".join(f"M{n(x + (j + .5) * st * 2)} {y + h - 34}h.1" for j in range(k // 2)), stroke="#f8d24a", w=5) + p(hem, lace[0]) + p(cut, tone)
                + p(f"M{x - 5} {y + 6}L{x + 6} {y - 13}H{x + w - 6}L{x + w + 5} {y + 6}Z", tone) + p(f"M{x - 5} {y + 6}L{x + 6} {y - 13}H{x + w - 6}L{x + w + 5} {y + 6}Z", "#ffffff", extra='opacity=".2"')
                + p(f"M{x - 5} {y + 6}H{x + w + 5}", stroke=deep, w=2))

    def portrait(x, y, frame, hair, cloth, hat):
        return (p(rect(x - 25, y - 70, 50, 70), frame) + p(f"M{x - 25} {y}V{y - 70}H{x + 25}", stroke="#f6dca0", w=3) + p(rect(x - 18, y - 63, 36, 56), "#5a3a1c") + p(rect(x - 16, y - 61, 32, 52), "#e6d8bc")
                + p(f"M{x - 16} {y - 9}q1 -17 16 -18t16 18Z", cloth) + p(f"M{x - 4} {y - 34}h8v10l-4 4l-4 -4Z", "#b8906c") + p(oval(x, y - 41, 9, 11), "#cda684")
                + p(f"M{x - 10} {y - 40}Q{x - 12} {y - 55} {x} {y - 54}T{x + 10} {y - 40}Q{x + 6} {y - 49} {x} {y - 48}T{x - 10} {y - 40}Z", hair)
                + (p(f"M{x - 16} {y - 49}Q{x} {y - 55} {x + 16} {y - 49}Q{x} {y - 44} {x - 16} {y - 49}ZM{x - 8} {y - 51}q0 -9 8 -9t8 9Z", "#d8b878") if hat else p(oval(x, y - 57, 5, 4), hair))
                + p(f"M{x - 4} {y - 42}h.1M{x + 4} {y - 42}h.1", stroke="#2a1a14", w=2) + p(f"M{x - 3} {y - 35}q3 2 6 0", stroke="#8a4a3a", w=1.4)
                + p(f"M{x - 16} {y - 40}L{x + 2} {y - 61}H{x + 9}L{x - 16} {y - 31}Z", "#ffffff", extra='opacity=".22"'))

    def bread(x, y, s):
        return (f'<g transform="translate({x} {y}) scale({s})">' + p("M-36 0Q-38 -32 0 -34T36 0Q0 5 -36 0Z", "#c4762a") + p("M-32 -8Q-26 -30 2 -32Q22 -30 30 -14Q8 -26 -32 -8Z", "#e8a850")
                + p("M-26 -8Q-8 -20 0 -29Q10 -18 27 -7M-6 -28Q-20 -18 -34 -12M8 -28Q20 -20 34 -12", stroke="#a85c1c", w=7) + p("M-26 -10Q-8 -22 0 -31Q10 -20 27 -9", stroke="#eab464", w=4) + p(oval(0, -34, 8, 7), "#d88c3a")
                + p(oval(-2, -36, 4, 3), "#f6cc84")
                + p("".join(f"M{n(-28 + r() * 56)} {n(-6 - r() * 20)}h.1" for _ in range(26)), stroke="#fff6e0", w=1.8) + "</g>")

    arch = [(240 * math.cos(math.pi * k / 34) + (r() - .5) * 5, -176 - 306 * math.sin(math.pi * k / 34) + (r() - .5) * 5, 14 + r() * 4) for k in range(35)]
    arch += [(sx * 240 + (r() - .5) * 6, y, 14 + r() * 3) for sx in (-1, 1) for y in range(-150, -10, 24)]
    green = "".join(f"M{n(x)} {n(y)}q{n(-24 + r() * 10)} {n(-10 + r() * 6)} {n(-26 + r() * 6)} {n(8 + r() * 10)}q18 2 26 -10q8 -18 {n(24 - r() * 6)} {n(-12 + r() * 14)}q-8 14 -24 12Z" for x, y, _q in arch)
    fruit = (p("M-34 -20H34Q30 0 12 2H-12Q-30 0 -34 -20Z", "#2a6aa8") + p("M-34 -20H34V-14H-33ZM-20 -8q4 6 9 0t9 0t9 0t9 0", stroke="#f6f1e2", w=2) + p(oval(-18, -28, 12, 12) + oval(4, -30, 12, 12) + oval(-6, -44, 11, 11), "#f08a1c")
             + p(oval(-22, -32, 4, 3) + oval(0, -34, 4, 3) + oval(-10, -48, 4, 3), "#ffd08a") + p("M10 -22Q34 -24 36 -50Q42 -24 20 -16ZM8 -24Q26 -32 26 -54Q34 -30 16 -18Z", "#f4cc3a", "#a8801c", 1.6))
    jug = (p("M-16 0Q-26 -22 -10 -38V-54H12V-38Q28 -22 18 0Z", "#b8562c") + p("M12 -50q22 0 16 22q-3 9 -9 11", stroke="#b8562c", w=5) + p("M-19 -20H20M-14 -8H18", stroke="#f6e2b8", w=2.4)
        + p("M-18 -14l4 -4l4 4l4 -4l4 4l4 -4l4 4l4 -4l4 4l4 -4", stroke="#2a8a8a", w=2) + p("M-11 -30q-6 10 -3 22", stroke="#f0a47c", w=3))
    return (p("M-256 -2H256Q200 12 0 12T-256 -2Z", "#1a0a10", extra='opacity=".28"') + p("M-240 -2V-176A240 306 0 0 1 240 -176V-2", stroke="#6a4a26", w=9) + tier(-150, -356, 300, 84, "#e0286a", "#8e0c3c", ("#fff4e4", "#f8c23a"), 0)
            + portrait(-94, -366, "#b8863a", "#3a2a24", "#5a4a6a", True) + portrait(0, -368, "#8a4a24", "#e4e0da", "#7a3a4a", False) + portrait(94, -366, "#b8863a", "#2a1c18", "#3a5a5a", False)
            + tier(-190, -276, 380, 104, "#7a30b8", "#40107a", ("#fff4e4", "#f07a3a"), 1) + sugar_skull(-132, -278, 1.15, "#1f9a8c", "#f04a7a") + sugar_skull(132, -278, 1.15, "#2f62d8", "#f2a01a")
            + f'<g transform="translate(-52 -280) scale(.92)">{fruit}</g><g transform="translate(56 -280) scale(.9)">{jug}</g>'
            + tier(-230, -176, 460, 176, "#f3eddf", "#b9ac98", ("#ffffff", "#e0286a"), 2) + bread(-66, -178, 1) + bread(72, -178, .88) + sugar_skull(4, -176, 1.4, "#e0286a", "#f2a01a")
            + sugar_skull(-150, -178, 1.1, "#8a3ac8", "#2fa85a") + sugar_skull(152, -178, 1.1, "#e8801a", "#2f62d8")
            + p(green, "#3f7a34") + marigolds(arch) + marigolds((x, -4 - (k % 2) * 7, 11) for k, x in enumerate(range(-214, 220, 18))))


def marigold_pot(_on: bool) -> str:
    """A painted terracotta pot full of marigolds, 130 high."""
    r = Rng(8)
    spots = [(-34, -84, 15), (32, -86, 15), (-12, -78, 14), (14, -76, 14), (-22, -106, 16), (22, -108, 16), (0, -98, 17), (-2, -124, 15), (-44, -102, 12), (43, -104, 12)]
    leaves = "".join(f"M0 -58Q{n(x * .7)} {n(y + 18)} {n(x * 1.25)} {n(y + 6 + r() * 14)}Q{n(x * .9)} {n(y + 34)} 0 -52Z" for x, y, _q in spots) + "M-20 -60q-34 -2 -44 -22q34 -4 44 22M20 -60q34 -2 44 -22q-34 -4 -44 22"
    return (f'<defs>{grad("mpt", ROUND, True)}</defs>' + p(oval(4, 0, 46, 6), "#1a0a10", extra='opacity=".3"') + p(leaves, "#3f7a34")
        + p("M-20 -62q-22 -6 -32 -18M20 -62q22 -6 32 -18M-6 -60q-6 -20 -12 -30M6 -60q6 -20 12 -30", stroke="#7ab04e", w=2)
            + p("M-32 -50H32L23 0H-23Z", "#bd5e30") + p("M-28 -28H28L26.500 -16H-26.500Z", "#f2e2bc") + p("M-26 -22l6 -5l6 5l-6 5ZM-10 -22l6 -5l6 5l-6 5ZM6 -22l6 -5l6 5l-6 5Z", "#2a6aa8") + p("M-36 -62H36V-48H-36Z", "#cf6e3c")
            + p("M-36 -48H36V-44H-35Z", "#7a3214", extra='opacity=".5"')
            + p("M-36 -62H36V-48L32 -48L23 0H-23L-32 -48H-36Z", "url(#mpt)") + p("M-32 -61H32", stroke="#f4b48c", w=2) + marigolds(spots))


def wedding_table(_on: bool) -> str:
    """The wedding cake on its table, champagne on ice, flutes. 240 wide, the table 112 high, the cake 170 more."""
    r = Rng(3)
    white, shade = "#fffdf8", "#c9bfb8"
    folds = "".join(f"M{x} -104q{n(-3 + r() * 6)} 50 {n((x) * .1 - 5)} 100h{n(7 + r() * 6)}q{n(-4 + r() * 5)} -50 {n(-x * .06)} -100Z" for x in range(-96, 100, 21))
    tiers = pearls = lace = ""
    for k, (w, y, h) in enumerate(((58, -134, 46), (42, -180, 42), (27, -222, 36))):
        tiers += p(f"M{-w} {y}V{y - h}Q0 {y - h - 8} {w} {y - h}V{y}Q0 {y + 8} {-w} {y}Z", white) + p(f"M{-w} {y}V{y - h}Q0 {y - h - 8} {w} {y - h}V{y}Q0 {y + 8} {-w} {y}Z", "url(#wdr)") + p(oval(0, y - h, w, 5), "#ffffff")
        pearls += "".join(f"M{n(-w + j * 2 * w / (9 - k * 2))} {n(y + 3.6 * (1 - (2 * j / (9 - k * 2) - 1) ** 2))}h.1" for j in range(10 - k * 2))
        lace += "".join(f"M{n(-w + j * w / 3)} {y - h + 5}q{n(w / 6)} 17 {n(w / 3)} 0" for j in range(6))
    roses = [(-30, -268, 9, 0), (-14, -272, 10, 1), (4, -270, 9, 2), (-22, -258, 8, 2), (24, -232, 10, 0), (36, -224, 9, 1), (30, -216, 8, 2),
             (-40, -190, 9, 1), (-30, -182, 10, 0), (-46, -180, 8, 2), (38, -142, 11, 1), (52, -138, 9, 0), (26, -136, 9, 2), (48, -150, 8, 2)]
    bloom = "".join(p(ruffle(x, y, q, 7), ("#f0a8ba", "#fff2ee", "#f6cdbe")[c]) + p(ruffle(x - 1, y - 1, q * .56, 5, .4), ("#dc7c96", "#f4d6d4", "#e8a894")[c]) for x, y, q, c in roses)
    leaf = "".join(f"M{x} {y}q-12 0 -17 9q13 3 17 -9q12 2 16 11q-13 1 -16 -11Z" for x, y, _q, _c in roses)

    def flute(x):
        return (p(f"M{x - 6} -152h12q0 22 -5 26h-2q-5 -4 -5 -26Z", "#eef4f6", extra='opacity=".75"') + p(f"M{x - 5.4} -146h10.8q-.6 16 -4.400 20h-2q-3.800 -4 -4.400 -20Z", "#eec25c")
            + p(f"M{x} -126v14M{x - 6} -111h12", stroke="#c8d4da", w=2) + p(f"M{x - 1} -140h.1M{x + 2} -135h.1M{x} -131h.1", stroke="#fffbe0", w=1.6))
    return (f'<defs>{grad("wdr", [(0, "#8a7488", .34), (.28, "#ffffff", 0), (.6, "#8a7488", .06), (1, "#6a5670", .42)], True)}{grad("wdc", [(0, "#ffffff", .3), (.4, "#ffffff", 0), (1, "#5a4a64", .3)])}</defs>'
        + p(oval(4, 0, 130, 10), "#14201a", extra='opacity=".26"')
            + p("M-112 -108H112L122 -4Q104 4 90 -3T58 -3T24 -2T-10 -3T-44 -2T-78 -3T-122 -4Z", "#fbf7f0") + p(folds, shade, extra='opacity=".6"')
            + p("M-112 -108H112L122 -4Q104 4 90 -3T58 -3T24 -2T-10 -3T-44 -2T-78 -3T-122 -4Z", "url(#wdc)")
            + p("".join(f"M{-112 + k * 56} -106q28 44 56 0q-28 22 -56 0Z" for k in range(4)), "#f2dfe0", "#d8b8bc", 1.4) + p("".join(ruffle(-112 + k * 56, -103, 8, 7) for k in range(5)), "#f0a8ba")
            + p("".join(ruffle(-112 + k * 56, -103, 4, 5) for k in range(5)), "#dc7c96")
            + p(oval(0, -109, 112, 7), "#ffffff", "#ddd2ca", 1.4)
            # champagne on ice on the right, flutes on the left, a small knife and plates
            + p("M76 -160l8 -4l5 9l9 30l-13 5l-11 -29Z", "#1f4a34") + p("M75 -161l9 -5l5 11l-10 4Z", "#e2bc54") + p("M66 -140H104L99 -108H71Z", "#c3ccd4") + p("M66 -140H104L99 -108H71Z", "url(#wdr)")
            + p("M66 -140H104M69 -124H101", stroke="#ffffff", w=2) + p("M70 -141l6 -7l7 6l6 -6l8 7Z", "#e6f4fa", "#b8d0dc", 1)
            + flute(-96) + flute(-80) + p(oval(-86, -106, 20, 3), "#e8e2da")
            # the cake on its silver stand
            + p("M-20 -112H20L12 -120H-12Z", "#aab4be") + p("M-70 -130Q0 -118 70 -130V-134Q0 -124 -70 -134Z", "#d2dae0", "#8e98a4", 1.4) + tiers + p(lace, stroke="#e6cdbf", w=2.2) + p(lace, stroke="#ffffff", w=1)
            + p(pearls, stroke="#fff8ee", w=6.6) + p(pearls, stroke="#dcc8b8", w=2)
            + p(leaf, "#6f9a5a") + bloom + p("".join(f"M{x} {y}h.1" for x, y in ((-60, -108), (44, -108), (-46, -106), (58, -106), (-20, -105))), stroke="#f0a8ba", w=5))


# ----------------------------------------------------------------------------- the kitchen
def kitchen(on: bool) -> str:
    """The fitted kitchen of Candlemas: painted cupboards under an oak worktop, a stoneware sink, a range cooker,
    and everything for the crêpes. 1130 long from x = 0; the floor is at y = 0, the worktop at -184."""
    r = Rng(17)
    paint, deep, brass = "#5a7f8c", "#34515c", "#d2a24a"
    o = p("M-6 -12H1130V4H-6Z", "#1a1410", extra='opacity=".35"') + p("M8 -14H1130V0H8Z", "#22333a") + p("M0 -166H1130V-14H0Z", paint)
    fronts = lines = shine = knobs = cups = ""
    for x, w, kind in ((8, 118, 1), (130, 118, 1), (252, 154, 2), (410, 118, 3), (532, 108, 1), (644, 104, 1), (1046, 90, 1)):
        parts = [(-160, 34), (-120, 100)] if kind == 1 else [(-112, 92)] if kind == 2 else [(-160, 40), (-114, 44), (-64, 44)]
        for y, h in parts:
            halves = [(x, w / 2 - 1), (x + w / 2 + 1, w / 2 - 1)] if kind == 2 else [(x, w)]
            for a, b in halves:
                fronts += rect(a, y, b, h)
                lines += f"M{n(a)} {y + h}H{n(a + b)}V{y}" + (f"M{n(a + 12)} {y + h - 12}V{y + 12}H{n(a + b - 12)}" if h > 50 else "")
                shine += f"M{n(a)} {y + h}V{y}H{n(a + b)}" + (f"M{n(a + 12)} {y + h - 12}H{n(a + b - 12)}V{y + 12}" if h > 50 else "")
            if h > 50:
                knobs += oval(x + (w - 8 if kind == 1 else w / 2 - 8), y + 22, 4, 4) + (oval(x + w / 2 + 8, y + 22, 4, 4) if kind == 2 else "")
            else:
                cups += f"M{n(x + w / 2 - 13)} {y + 22}q0 -11 13 -11t13 11Z"
    o += p(fronts, "#6a929e") + p(lines, stroke=deep, w=2.4) + p(shine, stroke="#9dbfc8", w=1.6) + p(knobs, brass, "#7a5418", 1.2) + p(cups, brass, "#7a5418", 1.2)
    # the worktop: glued oak staves, a rounded edge and its shadow
    staves = "".join(p(rect(x, -184, w, 10), r.pick(("#c89458", "#b98448", "#d4a469", "#c08c50"))) for x, w in ((-8 + k * 58, 58) for k in range(20)))
    o += (p("M0 -166H1130V-156H0Z", "#0e1a20", extra='opacity=".35"') + p("M-8 -184H1138V-166H-8Z", "#a8753e") + staves + p("M-8 -183H1138", stroke="#f2d2a0", w=2.4)
        + p("".join(f"M{x} {-181 + k % 3 * 3}h{30 + k % 4 * 9}" for k, x in enumerate(range(0, 1100, 47))), stroke="#8e5c2c", w=1, extra='opacity=".6"'))
    # the stoneware sink and its brass tap, a linen towel on its edge
    o += (p("M254 -186H404V-122Q404 -114 396 -114H262Q254 -114 254 -122Z", "#f6f3ec") + p("M254 -130V-122Q254 -114 262 -114H396Q404 -114 404 -122V-130Q400 -124 390 -124H268Q258 -124 254 -130Z", "#b9b8bc")
        + p("M260 -183H398V-179H260Z", "#c6c8ce") + p("M262 -170V-134", stroke="#ffffff", w=4)
          + p("M329 -186V-236Q329 -262 350 -262T371 -236V-226", stroke="#8a5e1c", w=9) + p("M329 -186V-236Q329 -262 350 -262T371 -236V-226", stroke=brass, w=6) + p("M327 -190V-236Q328 -258 344 -261", stroke="#fbe6a8", w=2)
          + p("M316 -186h26v-8h-26ZM300 -186h10v-14h-10ZM348 -186h10v-14h-10Z", brass, "#7a5418", 1.2) + p("M296 -203h18M344 -203h18", stroke=brass, w=5)
          + p("M352 -186H388V-128Q382 -124 376 -128T364 -127T352 -128Z", "#fbf8f0") + p("M352 -144H388M352 -138H388", stroke="#c8443c", w=3) + p("M362 -184V-130M377 -184V-130", stroke="#cfc8ba", w=2))
    # the range cooker: cream enamel, brass rail and taps, a glazed oven, cast-iron grids
    fire = "#ffb44a" if on else "#2a2024"
    o += (p("M756 -190H1042V-12H756Z", "#efe6d2", "#8e8470", 2) + p("M756 -156H1042V-150H756Z", "#b7ac94") + p("M1022 -190H1042V-12H1022Z", "#6a5f4a", extra='opacity=".22"')
        + p("".join(oval(782 + k * 34, -172, 9, 9) for k in range(8)), "#2e2c30", brass, 3) + p("".join(f"M{782 + k * 34} -172v-7" for k in range(8)), stroke="#fff4d8", w=2.4)
          + p("M770 -142H930V-26H770ZM942 -142H1030V-26H942Z", "#f8f1e2", "#a89c84", 2) + p("M786 -112H914V-46H786Z", "#1c181c", "#8e8470", 3) + p("M790 -108H910V-50H790Z", fire) + p("M790 -86H910M790 -68H910", stroke="#8e8a8c", w=2)
          + p("M800 -50L846 -108H862L816 -50Z", "#ffffff", extra='opacity=".16"')
          + p("M782 -127H918M954 -127H1018", stroke="#8a5e1c", w=7) + p("M782 -128H918M954 -128H1018", stroke=brass, w=4.4) + p("M770 -12v10h12v-10ZM1016 -12v10h12v-10Z", "#2e2c30")
          + p("M752 -198H1046V-188H752Z", "#2e2c30") + p("M752 -197H1046", stroke="#6e6c74", w=2) + p("M776 -198v-8h84v8M888 -198v-8h84v8M797 -206v8M839 -206v8M909 -206v8M951 -206v8", stroke="#17161a", w=5))
    # for the crêpes: the batter and its whisk, the stack, jam, sugar, eggs, milk, cider, flour and rolling pin
    y = -184
    o += (p(oval(86, y, 62, 4) + oval(200, y, 58, 4) + oval(480, y, 70, 4) + oval(620, y, 90, 4), "#3a2010", extra='opacity=".28"')
          + p(f"M62 {y - 44}L112 {y - 104}", stroke="#8e96a0", w=5) + p(f"M112 {y - 104}q26 -34 36 -24t-26 32ZM112 {y - 104}q18 -30 28 -20", stroke="#aab2bc", w=2.4)
          + p(f"M28 {y - 48}Q34 {y} 66 {y}H106Q138 {y} 144 {y - 48}Z", "#f4efe4") + p(f"M112 {y}Q138 {y - 6} 144 {y - 48}H128Q124 {y - 12} 96 {y}Z", "#9a8e80", extra='opacity=".3"')
          + p(f"M30 {y - 34}Q86 {y - 28} 142 {y - 34}M31 {y - 28}Q86 {y - 22} 141 {y - 28}", stroke="#4a7ab0", w=3)
          + p(oval(86, y - 48, 59, 9), "#ffffff", "#c9c0b0", 1.6) + p(oval(86, y - 47, 52, 6.500), "#f4dc9a") + p(f"M60 {y - 46}q14 -4 26 0t22 -1", stroke="#fff2c8", w=2.4) + p(f"M62 {y - 44}L78 {y - 63}", stroke="#8e96a0", w=5)
          + p(f"M44 {y - 36}q2 20 14 30", stroke="#ffffff", w=4))
    stack = "".join(p(f"M{n(156 + r() * 5)} {y - 12 - k * 5}Q200 {y - 4 - k * 5} {n(240 + r() * 5)} {y - 12 - k * 5}"
                      f"Q{n(244 + r() * 3)} {y - 17 - k * 5} 200 {y - 19 - k * 5}T{n(156 + r() * 5)} {y - 12 - k * 5}Z", ("#e6a84c", "#f2c472", "#d99438")[k % 3]) for k in range(10))
    top = y - 64
    o += (p(f"M142 {y - 8}H258Q246 {y} 222 {y}H178Q154 {y} 142 {y - 8}Z", "#fdfbf6", "#c4bcb0", 1.4) + stack + p(oval(200, top, 43, 7), "#f6cf80")
        + p("".join(oval(200 + dx, top + dy, 4, 1.4) for dx, dy in ((-26, 1), (-12, -3), (20, 3), (28, -2), (6, 4), (-18, 4))), "#c07c2a")
          + p(f"M176 {top - 2}Q200 {top - 9} 222 {top - 1}Q228 {top + 10} 220 {top + 20}Q214 {top + 24} 213 {top + 9}Q204 {top + 4} 194 {top + 8}Q190 {top + 16} 186 {top + 7}Q174 {top + 4} 176 {top - 2}Z", "#8e1830")
          + p(f"M184 {top - 2}Q200 {top - 6} 212 {top - 2}", stroke="#e0607a", w=2.4))
    o += (p(f"M424 {y}V{y - 38}Q424 {y - 44} 430 {y - 45}H454Q460 {y - 44} 460 {y - 38}V{y}Z", "#9a1c36") + p(f"M429 {y - 4}V{y - 38}", stroke="#ea8a9c", w=3.4) + p(f"M428 {y - 57}H456V{y - 45}H428Z", "#e8dcc4")
        + p(f"M422 {y - 47}Q424 {y - 60} 442 {y - 60}T462 {y - 47}Q452 {y - 51} 442 {y - 48}T422 {y - 47}Z", "#c83a40") + p(f"M428 {y - 53}h28M434 {y - 58}v9M442 {y - 59}v10M450 {y - 58}v9", stroke="#fbe8e0", w=1.4)
        + p(f"M430 {y - 32}H454V{y - 12}H430Z", "#fbf4e2") + p(f"M437 {y - 21}h10M439 {y - 17}h6", stroke="#7a5a4a", w=1.6) + p(oval(442, y - 26, 3, 3), "#c83a40")
          # the milk jug, sugar bowl and egg box
          + p(f"M476 {y}Q466 {y - 26} 480 {y - 46}L476 {y - 60}H508L504 {y - 46}Q518 {y - 26} 508 {y}Z", "#f8f5ee") + p(f"M506 {y - 52}q22 0 14 24q-3 8 -10 10", stroke="#a8a4ae", w=7.4)
          + p(f"M506 {y - 52}q22 0 14 24q-3 8 -10 10", stroke="#f8f5ee", w=5) + p(f"M496 {y}Q508 {y - 26} 496 {y - 58}H508L504 {y - 46}Q518 {y - 26} 508 {y}Z", "#8a8694", extra='opacity=".25"')
          + p(f"M473 {y - 22}Q492 {y - 17} 511 {y - 22}M475 {y - 34}Q492 {y - 29} 508 {y - 34}", stroke="#4a7ab0", w=2.4)
          + "".join(p(oval(552 + k * 19, y - 17, 8.500, 11), ("#e8c4a0", "#f4e4cf", "#dcb088")[k % 3]) + p(oval(549 + k * 19, y - 21, 2.6, 4), "#ffffff", extra='opacity=".6"') for k in range(3))
          + p(f"M538 {y - 14}q14 5 19 -3q5 8 14 0q5 8 14 0q5 8 21 3L602 {y}H542Z", "#a3a59a") + p(f"M540 {y - 7}H604", stroke="#7e8076", w=1.6)
          # flour in its paper sack, the rolling pin, a bottle of cider
          + p(f"M626 {y}Q622 {y - 40} 628 {y - 62}L634 {y - 70}L642 {y - 64}L652 {y - 71}L662 {y - 64}L672 {y - 70}L678 {y - 60}Q684 {y - 34} 680 {y}Z", "#e6d3ae")
          + p(f"M664 {y}Q672 {y - 34} 666 {y - 66}L672 {y - 70}L678 {y - 60}Q684 {y - 34} 680 {y}Z", "#8a6a3a", extra='opacity=".3"') + p(oval(652, y - 30, 17, 17), "#fbf6e8")
          + p(f"M652 {y - 18}v-24M652 {y - 24}l-7 -6M652 {y - 24}l7 -6M652 {y - 32}l-7 -6M652 {y - 32}l7 -6M652 {y - 39}l-5 -5M652 {y - 39}l5 -5", stroke="#b8862c", w=2.4)
          + p(f"M633 {y - 62}q8 6 18 0t22 2", stroke="#ffffff", w=4) + p(f"M702 {y}V{y - 52}Q702 {y - 66} 711 {y - 74}V{y - 98}H725V{y - 74}Q734 {y - 66} 734 {y - 52}V{y}Z", "#3a5a2c")
          + p(f"M711 {y - 98}H725V{y - 80}H711ZM713 {y - 104}h10v6h-10Z", "#e0b84e") + p(f"M702 {y - 44}H734V{y - 14}H702Z", "#f6ecd2") + p(oval(718, y - 30, 8, 8), "#c83a34") + p(f"M718 {y - 38}q2 -5 6 -5", stroke="#4a7a34", w=2.4)
          + p(f"M707 {y - 4}V{y - 54}Q708 {y - 62} 714 {y - 68}", stroke="#a8cc8a", w=3))
    # the utensils on their rail
    o += "<g transform=\"translate(0 -26)\">" + (p("M398 -346H566M410 -346v-12M554 -346v-12", stroke="#8a5e1c", w=6) + p("M398 -347H566", stroke=brass, w=3.6)
        + p("M424 -340V-290M456 -340V-296M494 -340V-300M534 -340V-292", stroke="#8a6238", w=6) + p("M422 -338V-292M454 -338V-298M492 -338V-302M532 -338V-294", stroke="#d8ac74", w=1.6)
          + p("M424 -290Q438 -286 436 -264Q424 -252 412 -264Q410 -286 424 -290Z", "#b4bcc6", "#737c88", 1.6) + p("M417 -278v14M424 -280v18M431 -278v14", stroke="#5a626e", w=2.4) + p("M446 -296H466L470 -256H442Z", "#3a3c44")
          + p("M450 -288l-2 26M456 -288v26M462 -288l2 26", stroke="#8a8e98", w=2)
          + p("M494 -300Q476 -274 484 -250Q494 -242 504 -250Q512 -274 494 -300ZM494 -300Q487 -272 494 -246Q501 -272 494 -300Z", stroke="#9aa2ae", w=2.4) + p("M534 -292q12 6 12 20t-12 16t-12 -16t12 -20Z", "#b98448", "#7a4e22", 1.6)
          + p("M528 -278q0 10 6 14", stroke="#e8c08a", w=2.4)) + "</g>"
    return o


def jar_shelf(_on: bool) -> str:
    """Preserving jars on an oak shelf with wrought brackets. 310 wide, the shelf at y = 0."""
    o = p("M-126 14v24q0 10 10 10q8 0 8 -7M126 14v24q0 10 -10 10q-8 0 -8 -7M-126 40Q-124 20 -96 14M126 40Q124 20 96 14", stroke="#6a6068", w=5)
    r = Rng(4)
    for x, h, fill, bits in ((-126, 52, "#ead6a6", "#c8a868"), (-78, 66, "#b8602e", "#7a3414"), (-28, 48, "#f6f1e6", "#d6cdbc"), (18, 62, "#7e2a22", "#4a120e"), (66, 54, "#dcb84e", "#a8801e"), (112, 42, "#7f9a4a", "#4e6a26")):
        jar = f"M{x - 19} -3V{-h + 8}Q{x - 19} {-h} {x - 12} {-h}H{x + 12}Q{x + 19} {-h} {x + 19} {-h + 8}V-3Q{x + 19} 0 {x + 15} 0H{x - 15}Q{x - 19} 0 {x - 19} -3Z"
        o += (p(jar, "#dbe7ea", extra='opacity=".7"') + p(f"M{x - 16} -3V{n(-h * .76)}Q{x} {n(-h * .76 - 4)} {x + 16} {n(-h * .76)}V-3Z", fill)
            + p("".join(f"M{n(x - 13 + r() * 26)} {n(-5 - r() * h * .66)}h.1" for _ in range(20)), stroke=bits, w=3.4)
              + p(jar, stroke="#9fb4bb", w=1.6) + p(f"M{x - 15} {-h}h30v-10h-30Z", "#b98448", "#7a4e22", 1.4) + p(f"M{x - 14} {-h - 7}h28", stroke="#e4bc84", w=2)
              + p(f"M{x - 13} -8V{-h + 10}", stroke="#ffffff", w=3.4, extra='opacity=".75"') + p(rect(x - 8, -24, 18, 13), "#fbf6e8") + p(f"M{x - 4} -19h10M{x - 4} -15h7", stroke="#6a5a4a", w=1.4))
    return o + p("M-152 0H152V13H-152Z", "#9a6a38") + p("M-152 1H152", stroke="#e0b47c", w=2.4) + p("M-140 7h60M-50 9h80M50 6h70", stroke="#6e4620", w=1.2) + p("M-150 13H150V17H-146Z", "#000000", extra='opacity=".2"')


# ----------------------------------------------------------------------------- the moon, the snowy shore
def lunar(x: float, y: float, r: float, tone: str, sea: str, op: float = 1) -> str:
    """The full moon with its ragged seas, its craters and their rays, darker towards the limb. No halo."""
    k = f"{n(x)}-{n(y)}".replace(".", "_")
    q = random.Random(18)
    # each sea is a cluster of patches along its middle line: (from, to, width), in radii
    seas, thin = "", ""
    for x0, y0, x1, y1, w in ((-.5, -.5, -.1, -.52, .2), (-.66, -.12, -.6, .22, .17), (-.5, .2, -.26, .36, .13), (.14, -.42, .32, -.36, .15), (.34, -.12, .5, .08, .15), (.5, .16, .58, .34, .09),
                              (.7, -.36, .74, -.3, .08), (-.3, -.24, .06, -.16, .08), (.3, .3, .38, .36, .07)):
        for t in range(7 if r > 30 else 4):
            u = t / (6 if r > 30 else 3)
            a, b, s = x0 + (x1 - x0) * u + q.gauss(0, w * .3), y0 + (y1 - y0) * u + q.gauss(0, w * .3), w * q.uniform(.45, .85)
            seas += oval(x + a * r, y + b * r, s * r, s * r * .86)
            thin += oval(x + a * r, y + b * r, s * r * 1.35, s * r * 1.2)
    pits = rims = ""
    for _ in range(46 if r > 30 else 12):
        a, d, s = q.uniform(0, math.tau), q.random() ** .5 * .9, r * (.012 + q.random() ** 4 * .05)
        cx, cy = x + math.cos(a) * d * r, y + math.sin(a) * d * r
        pits += oval(cx, cy, s, s)
        rims += f"M{n(cx - s)} {n(cy)}A{n(s)} {n(s)} 0 0 0 {n(cx + s)} {n(cy)}"
    tx, ty = x + .1 * r, y + .68 * r  # Tycho and its rays
    rays = "".join(f"M{n(tx + math.cos(a) * r * .08)} {n(ty + math.sin(a) * r * .08)}L{n(tx + math.cos(a) * r * h)} {n(ty + math.sin(a) * r * h * .8)}" for a, h in ((j * math.tau / 13, q.uniform(.16, .34)) for j in range(13)))
    disc = f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"'
    return (f'<g opacity="{op}"><radialGradient id="moon{k}" cx=".42" cy=".4" r=".62"><stop offset=".5" stop-color="{sea}" stop-opacity="0"/><stop offset="1" stop-color="{sea}" stop-opacity=".7"/></radialGradient>'
            f'<clipPath id="disc{k}">{disc}/></clipPath>{disc} fill="{tone}"/><g clip-path="url(#disc{k})">' + p(thin, sea, extra='opacity=".16"') + p(seas, sea, extra='opacity=".26"') + "</g>"
            + p(rays, stroke="#ffffff", w=r * .016, extra='opacity=".35"') + p(pits, sea, extra='opacity=".42"') + p(rims, stroke="#ffffff", w=r * .012, extra='opacity=".55"') + p(oval(tx, ty, r * .05, r * .05), "#ffffff", extra='opacity=".5"')
            + f'{disc} fill="url(#moon{k})"/></g>')


def retriever(_on: bool) -> str:
    """A golden retriever sitting in profile, looking right. 130 high, its paws on y = 0."""
    coat, deep, pale, line = "#cc8f42", "#95602a", "#efc684", "#7a4a1e"
    r = Rng(6)
    body = "M8 -96C-8 -88 -24 -64 -34 -40C-44 -18 -42 -4 -30 0H20L26 -34C36 -46 40 -66 32 -88Z"
    tufts = "".join(f"M{n(x)} {n(y)}q{n(4 + r() * 3)} 7 {n(1 + r() * 4)} 13" for x, y in ((16 + r() * 18, -82 + r() * 40) for _ in range(20)))
    back = "".join(f"M{n(4 - t * 36 + r() * 5)} {n(-84 + t * 62)}q-7 5 -8 13" for t in [k / 12 for k in range(13)])
    return (f'<defs>{grad("rtv", [(0, "#ffe2ac", .5), (.45, "#ffe2ac", 0), (1, "#5a3010", .4)])}</defs>' + p(oval(0, 0, 52, 5), "#1a1420", extra='opacity=".22"')
            + p("M-32 -14C-48 -2 -66 -2 -80 -14C-78 6 -58 12 -28 0Z", coat) + p("M-40 -4q-8 8 -18 6M-54 -4q-8 6 -16 2M-66 -6q-6 3 -10 0", stroke=deep, w=2.4) + p("M-36 -10C-50 -2 -64 -4 -76 -11", stroke=pale, w=2.6)
            # the far leg, the body, the haunch and the near leg
            + p("M22 -46L30 -8Q30 0 36 0H46Q46 -7 38 -9L36 -50Z", deep) + p(body, coat) + p(body, "url(#rtv)") + p(back, stroke=deep, w=2, extra='opacity=".65"')
            + p("M-34 -8C-42 -36 -16 -52 0 -38C12 -26 8 -10 0 -6L16 -7Q24 -6 22 0H-26Q-33 -2 -34 -8Z", coat) + p("M-30 -30C-18 -50 6 -42 5 -20Q4 -10 -2 -6", stroke=deep, w=2.4)
            + p("M-28 -22q6 -14 18 -16M-26 -12q4 -12 14 -14", stroke=pale, w=2.2)
            + p("M10 -54L14 -10Q12 0 20 0H34Q35 -7 27 -9L30 -54Z", coat) + p("M29 -50L26 -10", stroke=deep, w=2) + p("M23 0v-4M28 0v-4M11 0v-3M16 0v-3M40 0v-4", stroke=line, w=1.6)
            + p("M10 -84Q28 -66 36 -84Q40 -60 28 -42Q14 -46 10 -84Z", pale) + p(tufts, stroke="#fbe2b4", w=2.2)
            # the collar and its tag, the head
            + p("M4 -92Q18 -80 35 -88L36 -80Q20 -72 5 -83Z", "#b8283a") + p(oval(25, -73, 4.6, 4.6), "#e8c04a", "#8a5a10", 1.2)
            + p("M2 -106C0 -126 18 -136 34 -128C42 -124 44 -117 50 -114L64 -111C71 -109 71 -99 64 -97L46 -93C36 -82 6 -82 2 -106Z", coat) + p("M40 -121C44 -115 50 -113 64 -111C69 -109 70 -105 69 -102Q54 -104 42 -101Q34 -108 40 -121Z", pale)
            + p("M40 -96Q54 -92 65 -98", stroke=line, w=2) + p("M46 -94Q52 -84 60 -92L62 -97Q54 -93 46 -94Z", "#d8606a") + p("M62 -114Q71 -114 71 -108Q69 -104 65 -105Q61 -108 62 -114Z", "#241a1c") + p("M65 -112h2", stroke="#8a7a80", w=1.6)
            + p(oval(39, -114, 3.4, 3.8), "#241a1c") + p("M38 -115.500h.1", stroke="#ffffff", w=2) + p("M34 -120q5 -4 9 0", stroke=deep, w=2) + p("M48 -103h.1M52 -101h.1M56 -103h.1", stroke=deep, w=1.6)
            + p("M14 -126C2 -124 -6 -104 0 -86C4 -80 12 -84 16 -94C20 -104 24 -112 24 -120Q20 -126 14 -126Z", deep) + p("M12 -120C4 -114 0 -100 4 -88M17 -118C12 -110 10 -100 9 -90", stroke="#b87c3a", w=2))


def park_bench(_on: bool) -> str:
    """A slatted bench on cast-iron legs under the snow, a tartan blanket over its back. 210 wide, 92 high."""
    iron, wood, light, dark, snow, blue = "#2c3440", "#94603a", "#c08a58", "#5e3a20", "#ffffff", "#c4d0e8"
    o = p(oval(4, 1, 108, 7), "#26304e", extra='opacity=".2"')
    for x in (-84, 84):
        o += (p(f"M{x} -40V-92M{x - 2} -40Q{x - 6} -18 {x - 13} 0M{x + 2} -40Q{x + 6} -18 {x + 13} 0", stroke=iron, w=6) + p(f"M{x - 9} -14Q{x} -26 {x + 9} -14M{x} -40q-13 4 -9 14q5 5 8 -2M{x} -40q13 4 9 14q-5 5 -8 -2", stroke=iron, w=3)
              + p(f"M{x - 2} -88V-44", stroke="#6e7a8c", w=1.6) + p(f"M{x - 18} 0h10M{x + 8} 0h10", stroke=iron, w=5))
    for y, h in ((-88, 10), (-74, 10), (-60, 10), (-42, 7), (-35, 7)):
        o += (p(rect(-102, y, 204, h), wood) + p(f"M-102 {y + 1.4}H102", stroke=light, w=2) + p(f"M-102 {y + h - .8}H102", stroke=dark, w=1.6)
            + p(f"M-70 {y + h / 2}h34M-20 {y + h / 2 + 1}h46M44 {y + h / 2}h30", stroke=dark, w=1, extra='opacity=".6"'))
    o += p("M-92 -83h.1M-92 -69h.1M-92 -55h.1M92 -83h.1M92 -69h.1M92 -55h.1", stroke="#d8dce4", w=3)
    o += (p("M-105 -87Q-98 -100 -74 -98Q-50 -104 -20 -99T40 -100T86 -98Q102 -98 105 -87Q88 -84 70 -87T24 -86T-30 -87T-80 -86T-105 -87Z", snow)
        + p("M-103 -88Q-80 -91 -56 -88T0 -89T60 -88T103 -88Q88 -84 70 -87T24 -86T-30 -87T-80 -86T-103 -88Z", blue))
    o += p("M-106 -41Q-96 -54 -60 -51T10 -52T72 -51Q100 -54 106 -41Q86 -36 60 -39T0 -38T-60 -39T-106 -41Z", snow) + p("M-104 -41Q-60 -45 -10 -42T104 -41Q86 -36 60 -39T0 -38T-60 -39T-104 -41Z", blue)
    red, deep = "#b2303e", "#741626"
    cloth = "M20 -100Q44 -106 70 -100L74 -50L78 -26Q52 -18 24 -26L22 -52Z"
    o += (p(cloth, red) + p("M28 -102L31 -24M46 -103L48 -21M63 -102L69 -23M21 -86Q46 -90 71 -86M22 -66Q46 -70 73 -66M23 -40Q50 -34 76 -40", stroke=deep, w=5, extra='opacity=".7"')
        + p("M37 -103L39 -22M55 -103L59 -21M21 -76Q46 -80 72 -76M22 -56Q48 -60 74 -56M24 -31Q50 -24 77 -31", stroke="#f0dca8", w=1.8)
          + p("M22 -52Q48 -46 74 -50L75 -44Q48 -38 22.500 -45Z", "#3a0a18", extra='opacity=".28"') + p("".join(f"M{x} {n(-25 + (3 - abs(x - 51) * .11))}l{-1 + x % 3} 9" for x in range(26, 78, 5)), stroke="#f0dca8", w=1.8)
          + p("M20 -100Q44 -106 70 -100", stroke="#e0707a", w=2))
    return o


def rockets(_on: bool) -> str:
    """Three paper rockets on their sticks, planted in a mound of snow. 90 wide, 150 high."""
    o = ""
    for x, lean, c, c2, star in ((-26, -8, "#c8303e", "#7e1420", "#f6cc52"), (2, 1, "#2a6cb4", "#143e74", "#ffffff"), (30, 9, "#2f8a4c", "#14522a", "#f6cc52")):
        o += (f'<g transform="translate({x} 2) rotate({lean})">' + p("M0 0V-104", stroke="#8a5e34", w=4.4) + p("M-1 0V-104", stroke="#d8ac74", w=1.6) + p(rect(-11, -126, 22, 58), c) + p(rect(4, -126, 7, 58), c2, extra='opacity=".6"')
            + p(rect(-9, -126, 4, 58), "#ffffff", extra='opacity=".3"')
              + p("M-11 -120H11V-114H-11ZM-11 -80H11V-74H-11Z", "#f6cc52") + p("M0 -106l3 6l6 1l-4.500 4.500l1 6.500l-5.500 -3l-5.500 3l1 -6.500l-4.500 -4.500l6 -1Z", star)
              + p("M-15 -124L0 -154L15 -124Q0 -118 -15 -124Z", "#f2c23e", "#a87414", 1.4) + p("M-8 -127L-1 -146", stroke="#fff0b4", w=2.6)
              + p("M-11 -68h22l-3 6h-16Z", "#4a3a34") + p("M4 -62q8 6 3 13t5 12", stroke="#e8e0d0", w=2) + p("M-3 -88h6M-3 -84h6", stroke="#f6cc52", w=2) + "</g>")
    return p(oval(4, 6, 60, 6), "#26304e", extra='opacity=".18"') + o + p("M-56 8Q-46 -8 -26 -9Q-12 -16 4 -10Q22 -16 36 -8Q54 -6 60 8Z", "#ffffff") + p("M-56 8Q-30 -2 0 2T60 8Z", "#c4d0e8")


def laid_cloth(_on: bool) -> str:
    """The New Year's table: a damask cloth in deep folds with a gold braid. 200 wide, 100 high, its top at y = -100."""
    r = Rng(14)
    skirt = "M-98 -98H98L108 -4Q94 5 80 -2T54 -2T28 0T2 -2T-24 0T-50 -2T-78 -2T-108 -4Z"
    folds = "".join(f"M{x} -96q{n(-3 + r() * 6)} 48 {n(x * .11 - 5)} 94h{n(7 + r() * 7)}q{n(-4 + r() * 5)} -48 {n(-x * .07)} -94Z" for x in range(-84, 90, 21))
    lit = "".join(f"M{x} -92q{n(-2 + r() * 4)} 44 {n(x * .11)} 86" for x in range(-74, 90, 21))
    braid = "M-103 -20Q-88 -10 -78 -18T-52 -17T-26 -16T0 -17T26 -16T52 -17T78 -18T104 -20"
    return (f'<defs>{grad("lcl", [(0, "#ffffff", .3), (.4, "#ffffff", 0), (1, "#4a3a6a", .32)])}</defs>' + p(oval(4, 2, 118, 9), "#26304e", extra='opacity=".22"') + p(skirt, "#fbf7f0") + p(folds, "#b9aec8", extra='opacity=".55"')
        + p(lit, stroke="#ffffff", w=3) + p(skirt, "url(#lcl)")
            + p(braid, stroke="#8a6420", w=5) + p(braid, stroke="#e6bf58", w=3) + p("".join(f"M{x} {-12 - (x % 2)}v7" for x in range(-98, 102, 9)), stroke="#d0a23c", w=2)
            + p("".join(f"M{x} -56l5 7l-5 7l-5 -7Z" for x in range(-78, 90, 26)), stroke="#d9c08a", w=1.6, extra='opacity=".7"')
            + p("M-100 -92Q0 -78 100 -92L98 -100H-98Z", "#d6cce0") + p(oval(0, -100, 100, 11), "#ffffff", "#e0d8e6", 1.6) + p(oval(0, -100, 88, 8), stroke="#e6d6ac", w=1.4))


DRAWINGS.update({
    "rowboat": rowboat, "guitar": guitar, "drums": drums, "accordion": accordion, "tea-table": tea_table, "painting": painting, "painting-autumn": lambda on: painting(on, True),
    "pendant": pendant, "pendant-copper": lambda on: pendant(on, "#8a4a2a"),
    "sheep": sheep, "fountain": fountain, "tulip-tub": tulip_tub, "flower-stall": flower_stall, "yule-goat": yule_goat, "country-church": country_church, "copper-pans": copper_pans,
    "carnival-float": carnival_float, "ofrenda": ofrenda, "marigold-pot": marigold_pot, "wedding-table": wedding_table, "kitchen": kitchen, "jar-shelf": jar_shelf,
    "retriever": retriever, "park-bench": park_bench, "rockets": rockets, "laid-cloth": laid_cloth,
    "city-lamp": city_lamp, "pub": pub, "stall": stall, "tent-red": lambda on: small_tent(on, "#c23330"), "tent-blue": lambda on: small_tent(on, "#2a62b8"),
    "party-boat": party_boat, "iftar": iftar, "parade-truck": parade_truck,
    **{f"town-{k}": partial(town_house, k=k) for k in range(5)}, "town-menorah": partial(town_house, k=1, menorah=True),
    **{f"rooftops-{k}": partial(rooftops, k=k) for k in range(4)}, **{f"medina-{k}": partial(medina, k=k) for k in range(4)}, **{f"blanket-{k}": partial(blanket, k=k) for k in range(4)},
})

"""The old town of the Lunar New Year scene: karst mountains in the mist, shop houses with upturned
roofs, masts strung with lanterns, a dumpling stall and a string of firecrackers."""

from __future__ import annotations

import math
import random

import festivals as FE
from people import nightc

from scenery import _blend as blend
from scenery import _n as n
from scenery import f, motion

GOLD = "#e8b84a"


def karst(base: float, tall: float, seed: int, color: str, low: str) -> str:
    """A range of steep, rounded limestone peaks, as in ink paintings; firs cling to their shoulders."""
    r = random.Random(seed)
    x, d, firs = -380, f"M-380 {base}", ""
    while x < 740:
        w = r.uniform(46, 104)
        h = tall * r.uniform(.45, 1)
        a, b = x + w * r.uniform(.2, .34), x + w * r.uniform(.6, .76)
        d += f"C{n(x + w * .12)} {n(base - h * .3)} {n(a - w * .06)} {n(base - h * .95)} {n((a + b) / 2)} {n(base - h)}S{n(b + w * .08)} {n(base - h * .4)} {n(x + w)} {n(base - h * r.uniform(.02, .16))}"
        for _ in range(4):
            fx = r.uniform(a, b)
            fy = base - h * (.98 - abs(fx - (a + b) / 2) / w * 1.1)
            firs += f"M{n(fx)} {n(fy + 3)}l-3 0 3-8 3 8z"
        x += w * .8
    shade = f"karst{seed}"
    return (f'<linearGradient id="{shade}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="{low}"/></linearGradient>'
            f'<path d="{d}V{base + 40}H-380z" fill="url(#{shade})"/><path d="{firs}" fill="{blend(color, "#1a3a34", .35)}"/>')


def eave(cx: float, y: float, w: float, h: float, tile: str, over: float = 11) -> str:
    """A tiled roof whose corners sweep up: hip lines, rows of tiles with their round ends, a ridge."""
    dark, lite, a, b = blend(tile, "#000000", .32), blend(tile, "#ffffff", .22), w / 2, w * .3
    d = (f"M{n(cx - a - over)} {n(y + h - 9)}Q{n(cx - a)} {n(y + h + 1)} {n(cx - a + 9)} {n(y + h)}H{n(cx + a - 9)}Q{n(cx + a)} {n(y + h + 1)} {n(cx + a + over)} {n(y + h - 9)}"
         f"Q{n(cx + b + 6)} {n(y + h * .55)} {n(cx + b)} {n(y)}H{n(cx - b)}Q{n(cx - b - 6)} {n(y + h * .55)} {n(cx - a - over)} {n(y + h - 9)}z")
    k = round(w / 5)
    rows = "".join(f"M{f(cx - b + i * 2 * b / k)} {n(y + 1)}L{f(cx - a + 5 + i * (w - 10) / k)} {n(y + h - 1)}" for i in range(k + 1))
    ends = "".join(f"M{f(cx - a + 5 + i * (w - 10) / k)} {n(y + h)}h0" for i in range(k + 1))
    hips = "".join(f"M{n(cx + s * b)} {n(y)}Q{n(cx + s * (b + 6))} {n(y + h * .55)} {n(cx + s * (a + over))} {n(y + h - 9)}q{s * 3} -3 {s * 2} -7" for s in (-1, 1))
    return (f'<path d="{d}" fill="{tile}"/><path d="{rows}" stroke="{dark}" stroke-width="1.2"/><path d="{ends}" stroke="{lite}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="{hips}" stroke="{lite}" stroke-width="2" fill="none" stroke-linecap="round"/><path d="M{n(cx - b - 2)} {n(y)}H{n(cx + b + 2)}" stroke="{lite}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M{n(cx - b - 1)} {n(y)}q-3 -4 1 -7q0 4 4 6zM{n(cx + b + 1)} {n(y)}q3 -4 -1 -7q0 4 -4 6zM{n(cx - 4)} {n(y)}q4 -7 8 0z" fill="{lite}"/>')


def lattice(x, y, w, h, on, wood) -> str:
    """A paper window behind a fretwork of squares."""
    paper = "#ffcf73" if on else blend(wood, "#f0dcb8", .5)
    d = f"M{x} {y}h{w}v{h}h{-w}zM{f(x + w / 3)} {y}v{h}M{f(x + 2 * w / 3)} {y}v{h}M{x} {f(y + h / 3)}h{w}M{x} {f(y + 2 * h / 3)}h{w}"
    return f'<path d="M{x} {y}h{w}v{h}h{-w}z" fill="{paper}"/><path d="{d}" stroke="{wood}" stroke-width="1.2" fill="none"/>'


def shop_house(w: int, dark: bool, k: int) -> str:
    """A two-storey shop house: red columns, latticed doors or an open counter, couplets by the door, a
    sign with gilded strokes, a gallery upstairs, lanterns under the eaves."""
    r = random.Random(k + 40)
    N = lambda c, t=.36: nightc(c, dark, t)  # noqa: E731
    wall, wood, red = N(("#efe0c6", "#d8c6ae", "#e6cfa8", "#cdbfae")[k % 4]), N(("#6a3420", "#5a3a26")[k % 2]), N("#b8242a", .22)
    tile = N(("#3f5a58", "#57504e", "#4a5f4a", "#5a4a44")[k % 4], .3)
    up = 34 + k % 3 * 5  # height of the upper floor
    o = f'<path d="M4 0h{w - 8}v{-42 - up}h{8 - w}z" fill="{wall}"/><path d="M{w - 4} 0v{-42 - up}h-8v{42 + up}z" fill="#000" opacity=".12"/>'
    # upstairs: windows and a railing
    for q in range(3):
        o += lattice(round(10 + q * (w - 20) / 3 + 2), -38 - up + 12, round((w - 20) / 3 - 4), up - 18, dark and r.random() < .75, wood)
    rail = "".join(f"M{x} {-52}v7" for x in range(8, w - 6, 5))
    o += f'<path d="M6 -52h{w - 12}M6 -48.500h{w - 12}{rail}" stroke="{red}" stroke-width="1.4" fill="none"/>'
    # downstairs
    m = w / 2
    if k % 2:
        glow = "#ffc861" if dark else "#4a2c1c"
        o += f'<path d="M12 0v-30h{w - 24}v30z" fill="{glow}"/>'
        o += f'<path d="M14 -20h{w - 28}M14 -26h{w - 28}" stroke="{wood}" stroke-width="1.6"/>' + "".join(
            f'<path d="M{16 + i * 6} -20v-{3 + i % 3}h4v{3 + i % 3}zM{16 + i * 6} -26v-3h3v3z" fill="{N(("#c8402a", "#e8b84a", "#4a8a6a", "#e8dcc0")[i % 4], .2)}"/>' for i in range(int((w - 34) / 6)))
        o += f'<path d="M11 0v-12h{w - 22}v12z" fill="{wood}"/><path d="M11 -12h{w - 22}" stroke="{blend(wood, "#ffffff", .3)}" stroke-width="1.8"/>'
    else:
        o += "".join(lattice(round(m - 22 + i * 11), -30, 11, 18, dark, wood)
            + f'<path d="M{n(m - 22 + i * 11)} 0v-12h11v12z" fill="{wood}"/><path d="M{n(m - 20 + i * 11)} -2v-8h7v8z" stroke="{blend(wood, "#ffffff", .25)}" stroke-width=".8" fill="none"/>' for i in range(4))
        for x in (m - 30, m + 24):  # the couplets
            o += f'<path d="M{n(x)} -4v-26h6v26z" fill="{N("#d8242c", .12)}"/><path d="{"".join(f"M{n(x + 1.5)} {-26 + i * 6}h3M{n(x + 3)} {-28 + i * 6}v4" for i in range(4))}" stroke="{GOLD}" stroke-width=".9"/>'
    o += f'<path d="{"".join(f"M{x} 0v-34" for x in (8, w - 8))}" stroke="{red}" stroke-width="4"/><path d="M3 0h{w - 6}v-3h{6 - w}z" fill="{N("#9a9088")}"/>'
    o += eave(m, -46, w - 6, 11, tile, 7)
    # the sign over the door
    o += (f'<path d="M{n(m - 15)} -35h30v8h-30z" fill="{N("#2a1a14", .1)}" stroke="{GOLD}" stroke-width="1"/><path d="' + "".join(f"M{n(m - 11 + i * 8)} -33h5M{n(m - 8.5 + i * 8)} -34v6M{n(m - 11 + i * 8)} -30.500h5" for i in range(3))
        + f'" stroke="{GOLD}" stroke-width=".9"/>')
    o += eave(m, -62 - up, w, 24, tile)
    for x in (12, w - 12):
        lit = "#ff8a3a" if dark else "#d8242c"
        o += (f'<path d="M{x} -36v4" stroke="#2a1a14" stroke-width=".8"/><ellipse cx="{x}" cy="-27.5" rx="5.4" ry="4.8" fill="{lit}"/>'
            f'<path d="M{x - 2} -32q-2 4 0 9M{x + 2} -32q2 4 0 9" stroke="{blend(lit, "#5a0a0a", .4)}" stroke-width=".7" fill="none"/>'
              f'<path d="M{x - 2.5} -32.500h5M{x - 2.5} -22.800h5M{x} -22v4" stroke="{GOLD}" stroke-width="1.2"/>')
    return o


def mast(x: float, base: float, top: float, dark: bool) -> str:
    """A red lacquered mast with a gilded finial and a banner."""
    red = nightc("#b8242a", dark, .2)
    return (f'<path d="M{x - 6} {base}h12l-2 -7h-8z" fill="{nightc("#8f867e", dark)}"/><path d="M{x} {base - 6}V{top}" stroke="{red}" stroke-width="4"/><path d="M{x - 1} {base - 6}V{top}" stroke="#fff" stroke-width="1" opacity=".3"/>'
            f'<path d="M{x - 3} {top}h6M{x - 3} {top + 60}h6M{x - 3} {base - 40}h6" stroke="{GOLD}" stroke-width="3"/><path d="M{x - 4} {top - 1}q4 -3 4 -11q0 8 4 11z" fill="{GOLD}"/>')


def swag(x0, y0, x1, y1, sag, count, s, dark, i0=0) -> str:
    o = FE.cord(x0, y0, x1, y1, sag, "#3a2a20" if not dark else "#7a5a40", 1.1)
    for i, (x, y, _t) in enumerate(FE.curve_pts(x0, y0, x1, y1, sag, count)):
        o += FE.lantern(x, y + 22 * s, s, dark, i + i0)
    return o


def stall(x: float, base: float, dark: bool) -> str:
    """A dumpling stall: a cart under a red awning, towers of bamboo steamers, candied fruit on sticks."""
    N = lambda c, t=.3: nightc(c, dark, t)  # noqa: E731
    wood, red, cream = N("#8a5530"), N("#c8282c", .2), N("#fbf0dc")
    o = f'<ellipse cx="{x + 48}" cy="{base + 1}" rx="58" ry="4" fill="#000" opacity=".2"/><path d="M{x + 5} {base - 24}V{base - 78}M{x + 91} {base - 24}V{base - 78}" stroke="{wood}" stroke-width="3"/>'
    if dark:
        o += f'<path d="M{x + 6} {base - 70}h84v44h-84z" fill="#ffc861" opacity=".28"/>'
    o += FE.person(x + 62, base - 6, 60, "#3a5a8a", "#2a2a3a", FE.SKINS[1], FE.HAIRS[0], arm="down", hair_style="bun", accent="#f0e6d0")
    # the cart, its counter and wheels
    o += (f'<path d="M{x} {base - 26}h96v18h-96z" fill="{wood}"/><path d="M{x} {base - 20}h96M{x} {base - 14}h96" stroke="#000" stroke-width=".8" opacity=".28"/><path d="M{x - 3} {base - 30}h102v5h-102z" fill="{blend(wood, "#ffffff", .25)}"/>'
          f'<path d="M{x + 34} {base - 24}h28v14h-28z" fill="{red}"/>'
              f'<path d="M{x + 39} {base - 20}h7M{x + 42} {base - 22}v9M{x + 38} {base - 15}h8M{x + 51} {base - 21}h7M{x + 54} {base - 22}v10M{x + 50} {base - 16}h8" stroke="{GOLD}" stroke-width="1.2"/>')
    for wx in (x + 18, x + 78):
        o += (f'<circle cx="{wx}" cy="{base - 8}" r="8" fill="none" stroke="{N("#4a2e1c")}" stroke-width="2.4"/>'
              f'<path d="M{wx - 7} {base - 8}h14M{wx} {base - 15}v14M{wx - 5} {base - 13}l10 10M{wx + 5} {base - 13}l-10 10" stroke="{N("#4a2e1c")}" stroke-width="1.1"/>')
    # steamers in towers
    straw = N("#dcb070")
    for sx, c in ((x + 12, 4), (x + 32, 3)):
        for i in range(c):
            y = base - 31 - i * 7
            o += f'<path d="M{sx - 9} {y}v-6h18v6z" fill="{straw}"/><path d="M{sx - 9} {y - 1}h18M{sx - 9} {y - 5}h18" stroke="{blend(straw, "#5a3010", .4)}" stroke-width="1"/>'
        y = base - 31 - c * 7
        o += f'<path d="M{sx - 9} {y + 1}q9 -8 18 0z" fill="{blend(straw, "#ffffff", .2)}"/><path d="M{sx - 2} {y - 4}h4" stroke="{blend(straw, "#5a3010", .5)}" stroke-width="1.6"/>'
        o += motion("".join(f'<path d="M{sx + dx} {y - 6}q-4 -8 1 -14t0 -15" stroke="#fff" stroke-width="3.4" fill="none" '
            f'stroke-linecap="round" opacity=".3"><animate attributeName="opacity" values="0;.45;0" dur="3s" begin="-{i * 1.1:.1f}s" repeatCount="indefinite"/>'
                            f'<animateTransform attributeName="transform" type="translate" values="0 6;2 -10" dur="3s" begin="-{i * 1.1:.1f}s" repeatCount="indefinite"/></path>' for i, dx in enumerate((-4, 3))))
    # candied haws
    o += f'<path d="M{x + 84} {base - 30}v-18" stroke="{wood}" stroke-width="2.4"/><ellipse cx="{x + 84}" cy="{base - 50}" rx="5" ry="9" fill="{straw}"/>'
    for i in range(7):
        a = math.radians(-150 + i * 20)
        hx, hy = x + 84 + math.cos(a) * 5, base - 50 + math.sin(a) * 7
        o += f'<path d="M{f(hx)} {f(hy)}l{f(math.cos(a) * 14)} {f(math.sin(a) * 14)}" stroke="#d8242c" stroke-width="3.6" stroke-linecap="round" stroke-dasharray=".1 4.2"/>'
    # the awning
    n_ = 8
    st = 112 / n_
    o += "".join(f'<path d="M{f(x + 6 + i * 84 / n_)} {base - 96}h{f(84 / n_)}L{f(x - 8 + (i + 1) * st)} {base - 78}h{f(-st)}z" fill="{red if i % 2 == 0 else cream}"/>'
        f'<path d="M{f(x - 8 + i * st)} {base - 78}h{f(st)}q{f(-st / 2)} 8 {f(-st)} 0z" fill="{red if i % 2 == 0 else cream}"/>' for i in range(n_))
    return o + f'<path d="M{x + 5} {base - 96}h86" stroke="{GOLD}" stroke-width="2.4"/>'


def firecrackers(x: float, base: float, dark: bool) -> str:
    """A long string of firecrackers hung from a bamboo pole, going off at its foot."""
    cane = nightc("#9a9a4a", dark)
    top = base - 104
    o = (f'<path d="M{x - 34} {base}Q{x - 30} {top + 20} {x} {top}" stroke="{cane}" stroke-width="3" fill="none" stroke-linecap="round"/>'
         f'<path d="M{x - 34} {base}Q{x - 30} {top + 20} {x} {top}" stroke="#4a4a1a" stroke-width="3.4" stroke-dasharray="1 15" fill="none"/>')
    crack = "".join(f'<path d="M{x} {f(y)}l-7 5M{x} {f(y)}l7 5" stroke="#d8242c" stroke-width="3.6" stroke-linecap="round"/><path d="M{x - 6} {f(y + 4.3)}l-1.4 1M{x + 6} {f(y + 4.3)}l1.4 1" stroke="{GOLD}" stroke-width="3.4"/>' for y in [top
        + 8 + i * 6 for i in range(11)])
    sx, sy = x, top + 78
    r = random.Random(3)
    rays = "".join(f"M{f(math.cos(a) * 5)} {f(math.sin(a) * 5)}L{f(math.cos(a) * d)} {f(math.sin(a) * d)}" for a, d in ((i * .52 + r.uniform(-.1, .1), r.uniform(11, 21)) for i in range(12)))
    bits = "".join(f"M{f(r.gauss(0, 13))} {f(r.gauss(4, 11))}l2 1" for _ in range(22))
    puff = "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="{rr}" ry="{rr * .7:.1f}" fill="{"#f2ece4" if not dark else "#6a6070"}" opacity=".45"/>' for dx, dy, rr in ((-13, 12, 11), (12, 14, 12), (0, 18, 13), (-22, 17, 8), (23, 18, 8)))
    burst = (f'<g transform="translate({sx} {sy})">{puff}<g><animateTransform attributeName="transform" type="rotate" values="0;24;-10;0" dur=".5s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;.35;1;.6;1" dur=".45s" repeatCount="indefinite"/>'
             f'<path d="{rays}" stroke="#ffb02e" stroke-width="2.4" stroke-linecap="round"/><path d="{rays}" stroke="#fff6c8" stroke-width="1" stroke-linecap="round"/></g><path d="{bits}" stroke="#e8303a" stroke-width="2"/></g>')
    return o + motion(f'<g>{FE.sway(x, top, 2.5, .9)}<path d="M{x} {top}V{top + 76}" stroke="#4a2a1a" stroke-width="1.2"/>{crack}</g>{burst}')

"""Town squares: façades drawn once as symbols and repeated along the street, paving in perspective.

`terrace()` lines up the houses of a square; each style comes in a few variants, so a street of
fifteen houses costs no more than four."""

from __future__ import annotations

import math
import random

import people as PE

import scenery as SC

f, blend, big, nightc = SC.f, SC._blend, SC.big, PE.nightc
LIT = ("#ffe0a0", "#ffc861")


def paving(dark, stone, y0=360, y1=480, vx=300, rows=12, seed=1, col=46) -> str:
    """Setts running to a vanishing point: rows that deepen towards the viewer, joints staggered from
    one row to the next, a third of the stones a shade lighter or darker."""
    r = random.Random(seed)
    base = nightc(stone, dark)
    joint = blend(base, "#000000", .24)
    tones = {c: [] for c in (blend(base, "#ffffff", .13), blend(base, "#000000", .07), blend(base, "#000000", .13))}
    ys = [y0 + (y1 - y0) * (i / rows) ** 1.55 for i in range(rows + 1)]
    at = lambda x, y: round(vx + (x - vx) * (.5 + .5 * (y - y0) / (y1 - y0)))  # noqa: E731
    span = range(math.floor((-360 - vx) * 2 / col) - 1, math.ceil((720 - vx) * 2 / col) + 1)
    lines = "".join(f"M-360 {f(y)}H720" for y in ys[1:-1])
    for i in range(rows):
        a, b = ys[i], ys[i + 1]
        for k in span:
            x = vx + (k + i % 2 / 2) * col
            if at(x + col, b) < -360 or at(x, b) > 720:
                continue
            lines += f"M{at(x, a)} {f(a)}L{at(x, b)} {f(b)}"
            if r.random() < .36:
                r.choice(list(tones.values())).append(f"M{at(x, a)} {f(a)}H{at(x + col, a)}L{at(x + col, b)} {f(b)}H{at(x, b)}z")
    return (f'<path d="M-360 {y0}H720V{y1}H-360z" fill="{big(base)}"/>' + "".join(f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in tones.items())
            + f'<path d="{lines}" stroke="{joint}" stroke-width=".8" fill="none"/>')


def sash(x, y, w, h, on, frame, glass, nx=1, ny=2) -> str:
    """A casement: glass, a reflection or the light of the room, its bars."""
    fill = f'<path d="M{f(x)} {f(y)}h{w}v{h}h{-w}z" fill="{LIT[1] if on else glass}"/>'
    fill += (f'<path d="M{f(x)} {f(y)}h{w}v{f(h * .45)}h{-w}z" fill="{LIT[0]}"/>' if on else f'<path d="M{f(x + w * .1)} {f(y + h)}l{f(w * .5)} {-h}h{f(w * .26)}l{f(-w * .5)} {h}z" fill="#fff" opacity=".22"/>')
    d = f"M{f(x)} {f(y)}h{w}v{h}h{-w}z" + "".join(f"M{f(x + w * i / (nx + 1))} {f(y)}v{h}" for i in range(1, nx + 1)) + "".join(f"M{f(x)} {f(y + h * j / (ny + 1))}h{w}" for j in range(1, ny + 1))
    return fill + f'<path d="{d}" stroke="{frame}" stroke-width="1.3" fill="none"/>'


def awning(x, y, w, c, dark, d=11) -> str:
    c, white = nightc(c, dark), nightc("#fbf6ea", dark)
    n = max(4, round(w / 7))
    st = w / n
    o = f'<path d="M{f(x)} {y}h{w}l4 {d}h{-w - 8}z" fill="{white}"/>'
    o += "".join(f'<path d="M{f(x + i * st)} {y}h{f(st)}l{f(((i + 1) / n - .5) * 8)} {d}h{f(-st - 8 / n)}z" fill="{c}"/>' for i in range(0, n, 2))
    st2 = (w + 8) / n
    return o + "".join(f'<path d="M{f(x - 4 + i * st2)} {y + d}h{f(st2)}q{f(-st2 / 2)} 5 {f(-st2)} 0z" fill="{c if i % 2 == 0 else white}"/>' for i in range(n))


def flowers(x, y, w, dark, seed) -> str:
    """A window box: a trough, leaves, geraniums."""
    r = random.Random(seed)
    red, leaf = nightc(r.choice(["#e0303c", "#e8508a", "#f07a3a"]), dark), nightc("#4a8a3e", dark)
    leaves = "".join(f"M{f(x + r.uniform(0, w))} {f(y - r.uniform(0, 3))}h0" for _ in range(9))
    buds = "".join(f"M{f(x + r.uniform(0, w))} {f(y - r.uniform(1, 5))}h0" for _ in range(8))
    return (f'<path d="{leaves}" stroke="{leaf}" stroke-width="4" stroke-linecap="round"/><path d="{buds}" stroke="{red}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="M{f(x)} {f(y)}h{w}l-1 4h{2 - w}z" fill="{nightc("#a8623c", dark)}"/>')


def southern(w, h, wall, shutter, roof, dark, k) -> str:
    """A southern town house: limewash weathered at the foot, louvred shutters, a tiled roof on a
    génoise cornice, a shop or an arched door; window boxes, a balcony on one house in two."""
    r = random.Random(k * 7 + 3)
    N = lambda c: nightc(c, dark)  # noqa: E731
    c, sc, rc = N(wall), N(shutter), N(roof)
    dk, lt, fr = blend(c, "#000000", .2), blend(c, "#ffffff", .3), N("#fbf8f0")
    o = f'<path d="M0 0h{w}v{-h}h{-w}z" fill="{c}"/>'
    o += "".join(f'<path d="M{f(r.uniform(2, w - 22))} {f(-r.uniform(20, h - 20))}h{f(r.uniform(8, 20))}v{f(r.uniform(3, 9))}h{f(-r.uniform(6, 16))}z" fill="{lt if i % 2 else dk}" opacity=".22"/>' for i in range(7))
    o += f'<path d="M0 0h{w}v-26h{-w}z" fill="{dk}" opacity=".35"/><path d="M{w} 0v{-h}h-6v{h}z" fill="#000" opacity=".13"/><path d="M0 0v{-h}h3v{h}z" fill="#fff" opacity=".16"/>'
    # roof: a row of canal tiles seen from the front over two courses of génoise
    o += f'<path d="M-4 {-h}h{w + 8}l-5-13h{-w + 2}z" fill="{rc}"/><path d="{"".join(f"M{f(-2 + i * 6)} {-h}l{f(1.6 - i * 3.2 / (w / 6))}-13" for i in range(int(w / 6) + 1))}" stroke="{blend(rc, "#000000", .3)}" stroke-width="1"/>'
    o += "".join(f'<path d="M{-4 + j * 2} {-h + 1 + j * 4}{"q3 4.4 6 0" * int((w + 8 - j * 4) / 6)}z" fill="{blend(rc, "#ffffff", .22 - j * .12)}"/>' for j in (0, 1))
    floors, cols = int((h - 44) / 40), max(2, int(w / 34))
    gap = w / cols
    for fl in range(floors):
        y = -h + 18 + fl * 40
        for q in range(cols):
            x = (q + .5) * gap - 7
            on = dark and r.random() < .6
            closed = not on and r.random() < .16
            o += f'<path d="M{f(x - 2)} {y - 3}h18v30h-18z" fill="{lt}"/>'
            if closed:
                o += f'<path d="M{f(x)} {y}h14v25h-14z" fill="{sc}"/><path d="M{f(x + 7)} {y}v25' + "".join(f"M{f(x + 1)} {y + 3 + i * 3}h5M{f(x + 8)} {y + 3 + i * 3}h5" for i in range(7)) + '" stroke="#000" stroke-width=".7" opacity=".3"/>'
            else:
                o += sash(x, y, 14, 25, on, fr, N("#6f8fae"))
                o += f'<path d="M{f(x - 9)} {y - 1}h7v27h-7zM{f(x + 16)} {y - 1}h7v27h-7z" fill="{sc}"/><path d="' + "".join(f"M{f(x - 8)} {y + 2 + i * 3}h5M{f(x + 17)} "
                    f"{y + 2 + i * 3}h5" for i in range(8)) + '" stroke="#000" stroke-width=".7" opacity=".3"/>'
            o += f'<path d="M{f(x - 3)} {y + 27}h20" stroke="{fr}" stroke-width="2.4"/>'
            if (q + fl + k) % 3 == 0 and not (k % 2 and fl == 0):
                o += flowers(x - 2, y + 25, 18, dark, k * 9 + q + fl)
        if k % 2 and fl == 0:
            iron = "#23232a"
            o += f'<path d="M4 {y + 28}h{w - 8}" stroke="{iron}" stroke-width="2.6"/><path d="M5 {y + 16}h{w - 10}' + "".join(f"M{f(6 + i * 4)} {y + 16}v11" for i in range(int((w - 12) / 4) + 1)) + f'" stroke="{iron}" stroke-width=".9" fill="none"/>'
    # street level: a shop under its awning, or an arched door between two windows
    if k % 2 == 0:
        sh = N(["#2f5d62", "#7a2f2f", "#3a5a3a", "#5a4a7a"][k // 2 % 4])
        o += f'<path d="M5 0h{w - 10}v-32h{10 - w}z" fill="{sh}"/>' + sash(9, -26, w - 40, 20, dark, blend(sh, "#ffffff", .3), N("#50687e"), 2, 0)
        o += f'<path d="M{w - 26} 0v-27h15v27z" fill="{blend(sh, "#000000", .3)}"/>' + sash(w - 24, -25, 11, 15, dark, blend(sh, "#ffffff", .3), N("#50687e"), 0, 0)
        o += awning(6, -34, w - 12, ["#c83a3a", "#2a6a8a", "#e0a030", "#3a7a4a"][k // 2 % 4], dark)
    else:
        m = w / 2
        door = N(["#4a6a4a", "#6a3a2a", "#3a5a7a"][k // 2 % 3])
        o += (f'<path d="M{f(m - 11)} 0v-22a11 11 0 0 1 22 0v22z" fill="{lt}"/><path d="M{f(m - 8)} 0v-22a8 8 0 0 1 16 0v22z" fill="{door}"/>'
              f'<path d="M{f(m)} 0v-30M{f(m - 8)}-20h16M{f(m - 6)}-3v-13h4v13zM{f(m + 2)}-3v-13h4v13z" stroke="#000" stroke-width=".8" fill="none" opacity=".4"/>')
        for x in (8, w - 20):
            o += sash(x, -26, 12, 16, dark and x > 9, fr, N("#6f8fae")) + f'<path d="M{x - 2}-9h16" stroke="{fr}" stroke-width="2"/>'
    return o + f'<path d="M0 0h{w}" stroke="{blend(c, "#000000", .4)}" stroke-width="4"/>'


def haussmann(w, h, dark, k) -> str:
    """A Paris building: ashlar, French windows with moulded surrounds, running balconies on the
    second and top floors, a zinc mansard with dormers and chimney pots, a café or a coach door."""
    r = random.Random(k * 5 + 1)
    N = lambda c: nightc(c, dark)  # noqa: E731
    c = N(["#efe4cf", "#e8dcc6", "#f2e8d6", "#e4d6bf"][k % 4])
    lt, dk, zinc, iron = blend(c, "#ffffff", .4), blend(c, "#000000", .16), N("#7f8b9a"), "#25262e"
    o = f'<path d="M0 0h{w}v{-h}h{-w}z" fill="{c}"/><path d="' + "".join(f"M0 {-y}h{w}" for y in range(30, h, 7)) + f'" stroke="{dk}" stroke-width=".6" opacity=".7"/>'
    o += f'<path d="M{w} 0v{-h}h-4v{h}z" fill="#000" opacity=".14"/>'
    # zinc roof, dormers, chimneys
    o += f'<path d="M6 {-h - 24}v-9h15v9zM{w - 20} {-h - 24}v-7h12v7z" fill="{N("#c9a488")}"/><path d="' + "".join(f"M{x} {-h - (33 if x < 30 else 31)}v-5" for x in (9, 14, 19, w - 17, w - 11)) + f'" stroke="{N("#b85a3a")}" stroke-width="3"/>'
    o += f'<path d="M-1 {-h}h{w + 2}l-3-20q-2-5-8-5h{12 - w}q-4 0-6 5z" fill="{zinc}"/><path d="' + "".join(f"M{f(3 + i * (w - 6) / 9)} "
        f"{-h}v-22" for i in range(10)) + f'" stroke="{blend(zinc, "#000000", .22)}" stroke-width=".8"/><path d="M3 {-h - 23}h{w - 8}" stroke="{blend(zinc, "#ffffff", .4)}" stroke-width="1.6"/>'
    cols = max(2, round(w / 24))
    gap = w / cols
    for q in range(cols):
        x = (q + .5) * gap
        o += f'<path d="M{f(x - 7)} {-h - 1}v-14q7-5 14 0v14z" fill="{lt}"/>' + sash(x - 4, -h - 14, 8, 12, dark and r.random() < .5, lt, N("#5f7488"), 1, 0)
    o += f'<path d="M-3 {-h - 2}h{w + 6}v5h{-w - 6}z" fill="{lt}"/><path d="M-1 {-h + 4}h{w + 2}" stroke="{dk}" stroke-width="1.6" stroke-dasharray="2 2"/>'
    floors = round((h - 40) / 31)
    fh = (h - 38) / floors
    for fl in range(floors):
        y = -h + 9 + fl * fh
        wh = round(fh - 9)
        for q in range(cols):
            x = (q + .5) * gap - 5
            on = dark and r.random() < .55
            o += f'<path d="M{f(x - 3)} {f(y - 2)}h16v{wh + 2}h-16z" fill="{lt}"/><path d="M{f(x - 4)} {f(y - 2)}h18" stroke="{lt}" stroke-width="2.6"/><path d="M{f(x - 3)} {f(y)}h16" stroke="{dk}" stroke-width=".8"/>' + sash(x, y
                + 1, 10, wh - 1, on, N("#fbf8f0"), N("#6a8098"), 1, 2)
        whole = fl in (0, floors - 1)
        rail = [(1, w - 2)] if whole else [((q + .5) * gap - 9, 18) for q in range(cols)]
        for x, ln in rail:
            yy = y + wh
            o += (f'<path d="M{f(x)} {f(yy + 1)}h{f(ln)}" stroke="{lt if whole else iron}" stroke-width="{3 if whole else 1}"/>'
                  f'<path d="M{f(x)} {f(yy - 8)}h{f(ln)}M{f(x)} {f(yy - 1)}h{f(ln)}' + "".join(f"M{f(x + 1 + i * 3)} {f(yy - 8)}v7" for i in range(int(ln / 3))) + f'" stroke="{iron}" stroke-width=".8" fill="none"/>')
    if k % 2 == 0:  # a café
        green = N(["#1f4a3a", "#6a1f2a"][k // 2 % 2])
        o += f'<path d="M2 0h{w - 4}v-28h{4 - w}z" fill="{green}"/>' + "".join(sash(x, -21, 15, 18, dark, blend(green, "#ffffff", .25), N("#4a6072"), 0, 1) for x in range(6, w - 16, 20))
        o += awning(3, -31, w - 6, ["#c8303a", "#2a5ad8"][k // 2 % 2], dark, 9)
    else:
        m = w / 2
        o += (f'<path d="M0 0h{w}v-28h{-w}z" fill="{dk}" opacity=".5"/><path d="M{f(m - 11)} 0v-17a11 9 0 0 1 22 0v17z" fill="{lt}"/><path d="M{f(m - 8.5)} 0v-16a8.5 7 0 0 1 17 0v16z" fill="{N("#2f4a5a")}"/>'
              f'<path d="M{f(m)} 0v-23M{f(m - 8)}-12h16" stroke="#000" stroke-width=".9" opacity=".4"/>')
        for x in (7, w - 18):
            o += sash(x, -23, 11, 16, dark, lt, N("#6a8098"))
    return o + f'<path d="M0-29h{w}" stroke="{lt}" stroke-width="2.4"/><path d="M0 0h{w}" stroke="{blend(c, "#000000", .4)}" stroke-width="3"/>'


def mexican(w, h, wall, trim, dark, k) -> str:
    """A colonial house: bright limewash over a painted dado, a parapet, grilled windows with white
    surrounds and pots on their sills, a panelled door under an arch, a wrought lamp."""
    r = random.Random(k + 11)
    N = lambda c, t=.4: nightc(c, dark, t)  # noqa: E731
    c, tr, white = N(wall), N(trim), N("#fbf4e6", .35)
    dk, lt = blend(c, "#000000", .16), blend(c, "#ffffff", .2)
    o = f'<path d="M0 0h{w}v{-h}h{-w}z" fill="{c}"/>'
    o += "".join(f'<path d="M{f(r.uniform(4, w - 30))} {f(-r.uniform(50, h - 14))}h{f(r.uniform(12, 26))}v{f(r.uniform(4, 11))}h{f(-r.uniform(8, 20))}z" fill="{lt if i % 2 else dk}" opacity=".3"/>' for i in range(8))
    o += f'<path d="M0 0h{w}v-34h{-w}z" fill="{tr}"/><path d="M0-35h{w}" stroke="{white}" stroke-width="2.4"/><path d="M{w} 0v{-h}h-6v{h}z" fill="#000" opacity=".12"/>'
    o += f'<path d="M-2 {-h}h{w + 4}v-7h{-w - 4}z" fill="{white}"/><path d="M-3 {-h + 3}h{w + 6}" stroke="{dk}" stroke-width="2.4"/>'
    if k % 2:  # a stepped parapet; tiles on the other houses
        o += f'<path d="M{w * .28:.0f} {-h - 7}v-7h{w * .1:.0f}v-7h{w * .24:.0f}v7h{w * .1:.0f}v7z" fill="{c}" stroke="{white}" stroke-width="2.4"/><circle cx="{w * .5:.0f}" cy="{-h - 11}" r="3" fill="{dk}"/>'
    else:
        o += f'<path d="M-4 {-h - 6}{"q3.5-7 7 0" * int((w + 8) / 7)}z" fill="{N("#b8573a")}"/><path d="M-4 {-h - 6}h{w + 6}" stroke="{N("#7a3424")}" stroke-width="1.4"/>'
    dx = w * (.62 if k % 2 else .3)
    o += f'<path d="M{f(dx - 17)} 0v-46a17 17 0 0 1 34 0v46z" fill="{white}"/><path d="M{f(dx - 13)} 0v-46a13 13 0 0 1 26 0v46z" fill="{N(["#6a3a20", "#2f5a50", "#4a2f5a"][k % 3])}"/><path d="M{f(dx)} 0v-59M{f(dx - 13)}-44h26' + "".join(
        f"M{f(dx + sx)} {-y}h8v-10h-8z" for sx in (-11, 3) for y in (4, 18, 32)) + f'" stroke="#000" stroke-width="1" fill="none" opacity=".38"/><circle cx="{f(dx + 3)}" cy="-24" r="1.3" fill="#d8a83a"/>'
    wx = w * (.2 if k % 2 else .72)
    spots = [(wx - 9, -76)] + ([(w * .3 - 9, -h + 16), (w * .7 - 9, -h + 16)] if h > 158 else [])
    for i, (x, y) in enumerate(spots):
        on = dark and (i + k) % 3 != 1
        o += f'<path d="M{f(x - 4)} {f(y - 4)}h26v36h-26z" fill="{white}"/>' + sash(x, y, 18, 28, on, N("#5a3a24"), N("#3f5668"), 1, 1)
        o += f'<path d="M{f(x - 1)} {f(y + 8)}h20M{f(x - 1)} {f(y + 20)}h20' + "".join(f"M{f(x + 2 + j * 3.5)} {f(y - 1)}v30" for j in range(5)) + '" stroke="#1e1a1e" stroke-width=".9" opacity=".8"/>' + flowers(x - 2, y + 30, 22, dark, k * 5 + i)
    lx = dx + (24 if k % 2 else -22)
    return (o + f'<path d="M{f(lx)}-60v-8h5" stroke="#1e1a1e" stroke-width="1.4" fill="none"/><path d="M{f(lx + 2)}-66h6l-1 9h-4z" fill="{LIT[1] if dark else N("#dfe6ea")}" stroke="#1e1a1e" stroke-width=".8"/>'
            f'<path d="M0 0h{w}" stroke="{blend(tr, "#000000", .4)}" stroke-width="3"/>')


def terrace(makers, order, base=360, x0=-360, skip=None) -> str:
    """Houses side by side: `makers` is a list of (width, drawing), `order` the index of each one."""
    o = "<defs>" + "".join(f'<g id="house{i}">{d}</g>' for i, (_w, d) in enumerate(makers)) + "</defs>"
    x = x0
    for i in order:
        w = makers[i][0]
        if not (skip and skip(x, w)):
            o += f'<use href="#house{i}" x="{x}" y="{base}"/>'
        x += w
    return o

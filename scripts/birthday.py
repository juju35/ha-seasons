"""Birthdays: a party at home, the cake on the table and the balloons tied around it."""

from __future__ import annotations

import random

import festivals as FE
import interiors as IN
import people as PE
import scenery as SC

f, blend, motion, falling = SC.f, SC._blend, SC.motion, SC.falling
SKINS, HAIRS, figure, nightc = FE.SKINS, FE.HAIRS, PE.figure, PE.nightc


def gift(x, y, w, h, c, rib):
    """A wrapped box seen slightly from above and the left: lit front, shaded side, pale lid."""
    d = w * .35  # depth of the box
    side, top, rib2 = blend(c, "#000000", .28), blend(c, "#ffffff", .25), blend(rib, "#000000", .2)
    return (f'<ellipse cx="{f(x + w / 2 + d / 2)}" cy="{y + 1}" rx="{f(w * .75)}" ry="3" fill="#000" opacity="0.2"/>'
            f'<path d="M{x} {y}v{-h}h{w}v{h}z" fill="{c}"/>'
            f'<path d="M{x + w} {y}v{-h}l{f(d)} {f(-d * .5)}v{h}z" fill="{side}"/>'
            f'<path d="M{x} {y - h}l{f(d)} {f(-d * .5)}h{w}l{f(-d)} {f(d * .5)}z" fill="{top}"/>'
            f'<path d="M{f(x + w / 2 - 3)} {y}v{-h}h6v{h}z" fill="{rib}"/>'
            f'<path d="M{x + w} {f(y - h / 2 - 3)}l{f(d)} {f(-d * .5)}v6l{f(-d)} {f(d * .5)}z" fill="{rib2}"/>'
            f'<path d="M{f(x + w / 2 - 3)} {y - h}l{f(d)} {f(-d * .5)}h6l{f(-d)} {f(d * .5)}zM{x + 2} {f(y - h - d * .25 - 1)}h{w}l{f(d - 4)} 0" fill="{rib}" stroke="{rib}" stroke-width="2"/>'
            f'<path d="M{f(x + w / 2 + d / 2)} {f(y - h - d * .25)}c-12 -14 -20 -2 -9 2zM{f(x + w / 2 + d / 2)} {f(y - h - d * .25)}c12 -14 20 -2 9 2z" fill="{rib}"/>'
            f'<path d="M{f(x + w / 2 + d / 2 - 1)} {f(y - h - d * .25 - 6)}q-4 -3 -6 -1" stroke="#fff" stroke-width=".8" fill="none" opacity="0.5"/>')


def balloon(x, y, c, s, dl, tx, ty):
    """A glossy balloon tugging at a string tied at (tx, ty)."""
    g = f"bal{x:.0f}"
    return motion(f'<g><radialGradient id="{g}" cx="0.35" cy="0.3" r="0.75"><stop offset="0" stop-color="{blend(c, "#ffffff", .45)}"/>'
                  f'<stop offset="0.5" stop-color="{c}"/><stop offset="1" stop-color="{blend(c, "#000000", .3)}"/></radialGradient>'
                  f'<animateTransform attributeName="transform" type="translate" values="0 0;2 -6;0 0" dur="{f(4 + s)}s" begin="-{dl}s" repeatCount="indefinite"/>'
                  f'<path d="M{x} {f(y + 34 * s)}C{x} {f(y + 90)} {f(tx + (x - tx) * .3)} {f(ty - 50)} {tx} {ty}" stroke="#9a8a90" stroke-width=".9" fill="none"/>'
                  f'<path d="M{x} {f(y - 32 * s)}C{f(x + 30 * s)} {f(y - 32 * s)} {f(x + 28 * s)} {f(y + 18 * s)} {x} {f(y + 32 * s)}C{f(x - 28 * s)} {f(y + 18 * s)} {f(x - 30 * s)} {f(y - 32 * s)} {x} {f(y - 32 * s)}Z" fill="url(#{g})"/>'
                  f'<path d="M{f(x - 4 * s)} {f(y + 36 * s)}h{f(8 * s)}l{f(-4 * s)} {f(-6 * s)}z" fill="{blend(c, "#000000", .2)}"/>'
                  f'<ellipse cx="{f(x - 10 * s)}" cy="{f(y - 16 * s)}" rx="{f(3.4 * s)}" ry="{f(7 * s)}" transform="rotate(25 {f(x - 10 * s)} {f(y - 16 * s)})" fill="#fff" opacity="0.55"/></g>')


def cake(x, y, dark) -> str:
    """Two tiers on a footed stand: a glaze that drips, piped cream, strawberries, five candles."""
    N = lambda c: nightc(c, dark, .15)  # noqa: E731
    cream, pink, mint = N("#fffaf2"), N("#f4a3b8"), N("#8fd3c8")
    o = (f'<ellipse cx="{x}" cy="{y + 1}" rx="22" ry="4" fill="{N("#d8d2cc")}"/><path d="M{x - 5} {y}q3-8 0-12h10q-3 4 0 12z" fill="{N("#efeae4")}"/>'
         f'<ellipse cx="{x}" cy="{y - 13}" rx="56" ry="7" fill="{N("#d8d2cc")}"/><ellipse cx="{x}" cy="{y - 15}" rx="56" ry="7" fill="{N("#fbf8f4")}"/>')
    for w, b, h, c in ((44, y - 16, 34, pink), (29, y - 50, 27, mint)):
        body = f"M{x - w} {b - h}V{b}Q{x} {b + w * .22:.0f} {x + w} {b}V{b - h}z"
        n = 9 if w > 40 else 6
        st = 2 * w / n
        drip = f"M{x - w} {b - h}" + "".join(f"v{f(5 + (i * 5) % 7)}q{f(st / 4)} 4 {f(st / 2)} 0v{f(-3 - (i * 5) % 7)}q{f(st / 4)} -3 {f(st / 2)} 0v-2" for i in range(n)) + f"V{b - h}z"
        o += (f'<path d="{body}" fill="{c}"/><path d="{body}" fill="url(#cakeh)"/><path d="{drip}" fill="{cream}"/>'
              f'<ellipse cx="{x}" cy="{b - h}" rx="{w}" ry="{w * .15:.1f}" fill="{cream}"/><ellipse cx="{x}" cy="{b - h - .8:.1f}" rx="{w * .9:.0f}" ry="{w * .12:.1f}" fill="{blend(cream, c, .16)}"/>')
        o += "".join(f'<circle cx="{f(x - w + (i + .5) * 2 * w / (n * 2))}" cy="{f(b + w * .11 * (1 - ((i + .5) / n - 1) ** 2) - 1)}" r="3" fill="{cream}" stroke="{blend(cream, "#000000", .16)}" stroke-width=".5"/>' for i in range(n * 2))
    top = y - 77
    for i, dx in enumerate((-38, -33, 33, 38)):
        sx, sy = x + dx, y - 52 - (i in (1, 2)) * 2
        o += (f'<path d="M{sx - 5} {sy - 4}q5-4 10 0q-1 8-5 9q-4-1-5-9z" fill="{N("#d8242f")}"/><path d="M{sx - 5} {sy - 4}l3 1 2-3 2 3 3-1-2-2.500h-6z" fill="{N("#4a9a3a")}"/>'
              f'<path d="M{sx - 2} {sy - 1}v1M{sx + 2} {sy - 1}v1M{sx} {sy + 1.5}v1" stroke="#ffe6a0" stroke-width=".8"/>')
    for i in range(5):
        cx, cy = x - 20 + i * 10, top - (0 if i in (0, 4) else -2 if i == 2 else 0)
        c = ["#e8437a", "#3d8ee8", "#f2b12a", "#45b35a", "#8b5fd6"][i]
        o += (f'<path d="M{cx} {cy}v-19" stroke="{c}" stroke-width="3.6"/><path d="M{cx - 1.8:.1f} {cy - 4}l3.6-2M{cx - 1.8:.1f} {cy - 9}l3.6-2M{cx - 1.8:.1f} {cy - 14}l3.6-2" stroke="#fff" stroke-width="1.1"/>'
              f'<path d="M{cx} {cy - 19}v-2" stroke="#2a2420" stroke-width=".7"/>' + FE.flame(cx, cy - 21, .75, i))
    return o


def cupcake(x, y, c, dark) -> str:
    c = nightc(c, dark, .15)
    return (f'<path d="M{x - 7} {y - 8}h14l-2.5 9h-9z" fill="{nightc("#c98a52", dark, .15)}"/><path d="M{x - 4} {y - 8}l1 9M{x} {y - 8}v9M{x + 4} {y - 8}l-1 9" stroke="#000" stroke-width=".6" opacity=".25"/>'
            f'<path d="M{x - 8} {y - 8}q-1-4 3-4.500q0-4 4-4.500q1-2 2-2q0 2 1 2.400q4 .6 3 4q4 .8 3 4.600z" fill="{c}"/><path d="M{x - 5} {y - 9}q4-3 8-1" stroke="#fff" stroke-width="1.1" fill="none" opacity=".6"/>'
            f'<circle cx="{x}" cy="{y - 20}" r="2" fill="#d8242f"/>')


def birthday(dark: bool) -> str:
    cols = ["#e8437a", "#f2b12a", "#3d8ee8", "#45b35a", "#8b5fd6", "#f07a3a"] if not dark else ["#ff6f9c", "#ffc94e", "#6fb6ff", "#6fd08a", "#b896ff", "#ff9a5a"]
    wall, motif, floor = ("#f6e6dc", "#eccfc2", "#c8935e") if not dark else ("#3a2e44", "#4a3c56", "#5a3e2c")
    defs = (IN.defs(dark, "#8ec8ee" if not dark else "#0c1430", "#e4f2fb" if not dark else "#1e2a52") + PE.common_defs(dark, "#6a5040")
            + '<linearGradient id="cakeh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".3"/>'
               '<stop offset=".4" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient>')
    p = [IN.room(dark, wall, motif, floor, 130, 92, 150, 176, IN.garden(dark)), IN.curtains(130, 92, 150, 176, "#c84a6a", dark), FE.FLAMES]
    # family photographs, a chest of drawers with a plant under them
    for x, y, w, h, a, b in ((-90, 120, 60, 46, "#a8c8e0", "#7a9a5a"), (-20, 108, 40, 54, "#f0d2b0", "#c87a5a")):
        p.append(frame(x, y, w, h, dark, a, b))
    # swags of bunting pinned across the wall
    for i, (x0, y0, x1, y1) in enumerate(((-360, 40, -90, 30), (-90, 30, 190, 34), (190, 34, 456, 22), (456, 22, 740, 30))):
        p.append(FE.bunting(x0, y0, x1, y1, 26, 12, cols, "#8a7060" if not dark else "#b9a8c8", 17, 5 + i * .4, "tri") + f'<circle cx="{x1}" cy="{y1}" r="2.6" fill="{nightc("#c8a040", dark)}"/>')
    if dark:
        p.append(FE.fairy(330, 78, 740, 84, 22, 24, "#1e1826", cols, True, 1))
    for x, y, ci, s, dl in ((646, 168, 0, .95, 0), (694, 146, 2, 1.05, 1), (676, 212, 1, .9, 2), (712, 208, 4, .8, 1.5)):
        p.append(balloon(x, y, cols[ci], s, dl, 684, 360))
    for x, y, ci, s, dl in ((442, 176, 3, .9, .5), (474, 146, 5, .95, 2.5), (490, 200, 4, .8, 1.2)):
        p.append(balloon(x, y, cols[ci], s, dl, 462, 362))
    # a parent behind the table, the table and its treats
    p.append(figure(620, 432, 196, "#3a6a8a", "#2a2a3a", SKINS[1], HAIRS[2], pose=("wave", (-5, -62)), hair_style="long", hat="party", dark=dark, cast=False))
    p.append(IN.table(452, 690, 372, "#fbfaf6", dark, 66, cols[0]))
    p.append(cake(552, 370, dark))
    for x, c in ((464, "#f7b6c8"), (480, "#b8e0f4"), (650, "#fbe08a"), (669, "#f7b6c8")):
        p.append(cupcake(x, 369, c, dark))
    for x, c in ((494, "#f07a3a"), (628, "#e8437a")):
        p.append(f'<path d="M{x - 5} 354h10l-1.5 15h-7z" fill="#fff" opacity=".4"/><path d="M{x - 4.5} 359h9l-1 10h-7z" fill="{c}" opacity=".8"/><path d="M{x + 1} 366l5-19" stroke="{cols[2]}" stroke-width="1.3"/>')
    # presents, two children in party hats
    p.append(gift(338, 458, 40, 30, cols[4], cols[1]) + gift(362, 470, 28, 20, cols[2], cols[5]) + gift(-150, 462, 36, 28, cols[0], cols[1]) + gift(-108, 470, 26, 18, cols[3], cols[5]))
    p.append(figure(434, 470, 124, "#e8a02e", "#3a4a7a", SKINS[3], HAIRS[0], kind="child", pose=("up", "up"), hat="party", hair_style="curly", dark=dark))
    p.append(figure(676, 472, 118, "#d8507a", "#d8507a", SKINS[0], HAIRS[4], kind="child", pose=("front", "front"), hat="party", hair_style="braids", dress=-20, dark=dark,
                    hold=lambda hr, hl, u: gift((hr[0] + hl[0]) / 2 - 9 * u, hr[1] + 3 * u, 15 * u, 11 * u, cols[2], cols[1])))
    r = random.Random(147)
    p.append("".join(falling(f'<rect x="-2.5" y="-4" width="5" height="8" rx="1" fill="{r.choice(cols)}"/>', r.uniform(400, 740), r.uniform(-60, 20), r.uniform(7, 11), r.uniform(0, 11)) for _ in range(18)))
    for i in range(7):  # paper streamers on the floor
        x, y = r.uniform(-300, 320), r.uniform(420, 472)
        p.append(f'<path d="M{f(x)} {f(y)}' + "q3-9 9-6t5 6-5-1 4-7 9 3" * 3 + f'" stroke="{cols[i % 6]}" stroke-width="2" fill="none" stroke-linecap="round"/>')
    p.append(SC.veil(dark, .3))
    return SC.svg("".join(p), defs)


def frame(x, y, w, h, dark, sky, land) -> str:
    """A framed picture: moulding, mount, a landscape."""
    N = lambda c: nightc(c, dark)  # noqa: E731
    return (f'<path d="M{x + 2} {y + 3}h{w}v{h}h{-w}z" fill="#000" opacity=".14"/><path d="M{x} {y}h{w}v{h}h{-w}z" fill="{N("#8a6238")}"/><path d="M{x + 1} {y + h - 1}V{y + 1}h{w - 2}" stroke="#fff" stroke-width="1" fill="none" opacity=".35"/>'
            f'<path d="M{x + 4} {y + 4}h{w - 8}v{h - 8}h{8 - w}z" fill="{N("#f8f2e4")}"/><path d="M{x + 9} {y + 9}h{w - 18}v{h - 18}h{18 - w}z" fill="{N(sky)}"/>'
            f'<path d="M{x + 9} {y + h - 9}v{f(-h * .2)}q{f((w - 18) * .3)} {f(-h * .2)} {f((w - 18) * .55)} {f(-h * .04)}t{f((w - 18) * .45)} {f(-h * .03)}V{y + h - 9}z" fill="{N(land)}"/>')

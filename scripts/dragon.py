"""The dragon dance of the Lunar New Year: a scaled dragon carried on poles, chasing a flaming pearl."""

from __future__ import annotations

import math

import festivals as FE

from scenery import _blend as blend
from scenery import _n as n
from scenery import f, lin, motion

DUR = 4.8
PHASES = [k * math.pi / 3 for k in range(7)]  # one ripple of the body, in six steps
TAIL, NECK = 226, 604


def spine(x: float, ph: float) -> float:
    """Height of the body at x: a wave that runs to the tail, the neck lifted towards the pearl."""
    lift = max(0, (x - 520) / 84) ** 2 * 12
    return 378 - 14 * math.sin((x - TAIL) / 45 + ph) - lift


def girth(x: float) -> float:
    """Half the thickness of the body: full behind the neck, tapering over the last third."""
    return 16.5 * min(1, .3 + .7 * ((x - TAIL) / 130) ** .8)


def ripple(shape) -> str:
    """The `d` of shape(phase) at rest and its animation over a ripple."""
    return f'd="{shape(0)}"', f'<animate attributeName="d" values="{";".join(shape(p) for p in PHASES)}" dur="{DUR}s" repeatCount="indefinite"/>'


def drawn(shape, paint: str) -> str:
    d, anim = ripple(shape)
    return f"<path {d} {paint}>{anim}</path>"


def riding(x: float, inner: str) -> str:
    """A part fixed to the body at x, that rises and falls with it."""
    ys = ";".join(f"0 {f(spine(x, p) - spine(x, 0))}" for p in PHASES)
    return f'<g><animateTransform attributeName="transform" type="translate" values="{ys}" dur="{DUR}s" repeatCount="indefinite"/>{inner}</g>'


def band(a: float, b: float, step: int = 14):
    """The strip of the body between two heights, in half thicknesses (-1 the back, 1 the belly)."""
    xs = [*range(TAIL, NECK, step), NECK]

    def shape(ph):
        top = "L".join(f"{x} {n(spine(x, ph) + a * girth(x))}" for x in xs)
        low = "L".join(f"{x} {n(spine(x, ph) + b * girth(x))}" for x in reversed(xs))
        return f"M{top}L{low}z"
    return shape


def scales(ph) -> str:
    out = ""
    for j, t in enumerate((-.78, -.38, .02)):
        for x in range(TAIL + 24 + j % 2 * 6, NECK - 4, 12):
            g = girth(x)
            out += f"M{x} {n(spine(x, ph) + t * g)}q-8 {n(g * .2)} 0 {n(g * .4)}"
    return out


def crest(ph) -> str:
    """Flames along the back, leaning towards the tail."""
    out = ""
    for x in range(TAIL + 16, NECK - 8, 15):
        g, y = girth(x), spine(x, ph) - girth(x) + 2
        out += f"M{x + 9} {n(y)}q-6 {n(-g * .3)} -17 {n(-g * .72)}q4 {n(g * .5)} 3 {n(g * .72)}z"
    return out


def ribs(ph) -> str:
    return "".join(f"M{x} {n(spine(x, ph) + .46 * girth(x))}q-3 {n(girth(x) * .25)} -1 {n(girth(x) * .5)}" for x in range(TAIL + 14, NECK, 9))


def head(red, dark_red, gold, dark_gold, jade, dark_jade) -> str:
    """The lion-dragon head, seen from the side and facing right; (0, 0) is where the neck joins it."""
    pale = blend(gold, "#ffffff", .55)
    mane = "".join(f'<path d="M{x} {y}q{a} {b} {c} {d}q{e} {g} {h} {i}z" fill="{col}"/>' for x, y, a, b, c, d, e, g, h, i, col in (
        (4, -22, -20, -14, -38, -10, 14, 6, 34, 26, dark_jade), (2, -12, -24, -8, -44, 4, 18, 4, 42, 18, jade), (0, 0, -22, 0, -40, 16, 20, 0, 42, 6, dark_jade),
        (4, 10, -14, 8, -26, 28, 16, -6, 34, -18, jade), (8, -26, -10, -16, -26, -22, 8, 12, 22, 34, gold), (6, -4, -18, -2, -32, 8, 16, 2, 34, 6, gold), (8, 10, -8, 10, -12, 26, 12, -8, 22, -20, gold)))
    antler = "".join(f'<g transform="translate({dx} {dy})"><path d="M14 -30q-4 -14 -18 -20q-8 -4 -16 -2M4 -44q0 -10 -6 -16M-6 -51q-8 2 -12 8" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"/></g>'
                     for dx, dy, c, w in ((9, -1, dark_gold, 4.6), (0, 0, dark_gold, 5.6), (0, -.6, gold, 3.6), (-.4, -1.4, pale, 1)))
    jaw = (f'<g><animateTransform attributeName="transform" type="rotate" values="0 14 4;7 14 4;0 14 4" dur="{DUR / 2}s" repeatCount="indefinite"/>'
           f'<path d="M12 0q4 14 20 17q14 3 25 -1q5 -3 3 -9q-12 3 -24 -1q-12 -3 -18 -8z" fill="{dark_red}"/><path d="M12 2q6 12 21 14q12 2 23 -1q4 -2 3 -6q-12 3 -24 -1q-12 -3 -17 -8z" fill="{red}"/>'
           f'<path d="M18 11q14 9 38 5" stroke="{gold}" stroke-width="2" fill="none"/><path d="M30 7l2 -6 3 7zM39 9l2 -5 3 5zM48 9l3 -8 4 7z" fill="#fffaf0"/>'
           f'<path d="M24 14q-6 12 2 24q0 -10 6 -14q-2 10 5 18q0 -12 6 -18q0 8 6 13q1 -12 -2 -20z" fill="{gold}"/><path d="M29 17q-2 8 -1 13M37 19q-1 8 1 14M44 19q0 5 2 10" stroke="{dark_gold}" stroke-width="1" fill="none"/></g>')
    mouth = '<path d="M12 -4q22 -2 48 0q0 6 -4 9q-24 4 -42 -4z" fill="#5a0a12"/><path d="M20 3q14 -7 28 -1q8 3 14 -2q-2 9 -13 8q-14 0 -29 -5z" fill="#f0607a"/><path d="M26 2q12 -3 24 2" stroke="#c83a58" stroke-width="1" fill="none"/>'
    skull = (f'<path d="M-2 -20Q2 -34 18 -34Q28 -33 32 -24Q42 -27 50 -28Q62 -28 66 -18Q68 -8 60 -4Q46 -7 34 -3Q22 1 14 5Q2 8 -4 -2z" fill="{dark_red}"/>'
             f'<path d="M-1 -20Q3 -32 18 -32Q27 -31 31 -22Q42 -25 50 -26Q61 -26 64 -18Q66 -10 59 -6Q46 -9 33 -5Q21 -1 13 3Q3 5 -3 -3z" fill="url(#dragonv)"/>'
             f'<path d="M4 -24Q8 -30 17 -29M40 -22Q50 -25 58 -21" stroke="#fff" stroke-width="1.8" fill="none" opacity=".4" stroke-linecap="round"/>'
             # the lip, its fangs, the nostril
             f'<path d="M62 -6Q46 -10 33 -5Q21 -1 13 3" stroke="{gold}" stroke-width="2.6" fill="none" stroke-linecap="round"/><path d="M56 -6l3 10 3 -9zM46 -8l1 6 4 -6zM36 -6l1 6 4 -7zM26 -3l1 6 4 -7z" fill="#fffaf0"/>'
             f'<path d="M52 -26q-2 -8 6 -9q8 0 9 8q0 5 -5 7" fill="{red}" stroke="{dark_red}" stroke-width=".8"/>'
             f'<path d="M55 -27q0 -5 4 -5q4 0 4 5q-1 3 -4 2q-2 -1 -1 -3" stroke="{gold}" stroke-width="1.8" fill="none" stroke-linecap="round"/><ellipse cx="60" cy="-22" rx="2.4" ry="1.5" fill="#3a0a10"/>'
             # scales of the cheek, frill
             f'<path d="M2 -14q-5 3 0 7M8 -10q-5 3 0 7M8 -20q-5 3 0 7M14 -15q-4 3 0 6M38 -18q-4 2 0 5M44 -19q-4 2 0 5M50 -18q-3 2 0 4" stroke="{dark_red}" stroke-width="1.1" fill="none"/>'
             f'<path d="M6 0q-12 -2 -20 5q9 0 11 3q-6 1 -9 7q10 -2 14 -1q-2 3 -2 7q8 -8 14 -17z" fill="{gold}"/><path d="M4 3q-7 0 -12 3M5 7q-5 1 -8 5" stroke="{dark_gold}" stroke-width="1" fill="none"/>'
             # the eye under its brow of flames
             f'<circle cx="25" cy="-24" r="8.2" fill="{dark_gold}"/><circle cx="25" cy="-24.4" r="7.2" fill="{gold}"/>'
             f'<circle cx="25.6" cy="-24.4" r="5.4" fill="#fffdf6"/><circle cx="27.4" cy="-24" r="3" fill="#1a0c0c"/><circle cx="28.4" cy="-25.2" r="1" fill="#fff"/>'
             f'<path d="M14 -27Q20 -38 34 -31Q30 -31 28 -29Q21 -32 14 -27z" fill="{jade}"/><path d="M16 -31q-6 -5 -13 -4q5 3 6 7zM22 -34q-3 -7 -9 -9q2 5 2 10z" fill="{jade}"/>')
    ear = f'<path d="M4 -24q-12 -8 -22 -5q8 4 9 9q8 1 14 -1z" fill="{red}" stroke="{dark_red}" stroke-width=".8"/><path d="M1 -23q-8 -4 -13 -4" stroke="{gold}" stroke-width="1.4" fill="none"/>'
    whiskers = "".join(f'<path d="{d}" stroke="{gold}" stroke-width="{w}" fill="none" stroke-linecap="round"><animate attributeName="d" values="{d};{e};{d}" dur="{DUR / 2}s" repeatCount="indefinite"/></path>' for d, e, w in (
        ("M58 -12Q76 -8 78 8T92 22", "M58 -12Q78 -12 80 2T96 12", 1.8), ("M52 -10Q62 2 60 16T70 34", "M52 -10Q64 0 64 14T76 28", 1.5)))
    return mane + antler + ear + mouth + jaw + skull + whiskers


def dancer(x: float, k: int, holder: str = "both", **kw) -> str:
    """A dancer in a silk suit: a sash, gold cuffs on the shins."""
    top = ("#f2b830", "#d8322a")[k % 2]
    return (FE.person(x, 474, 58, top, ("#c8281f", "#f0b429")[k % 2], FE.SKINS[k % 5], FE.HAIRS[k % 3], arm=holder, shoes="#17141c", **kw)
            + f'<path d="M{f(x - 6)} 441q6 3 12 0v4q-6 3 -12 0z" fill="{("#c8281f", "#f0b429")[k % 2]}"/><path d="M{f(x + 3)} 445l4 9 2 -1 -3 -9z" fill="{("#c8281f", "#f0b429")[k % 2]}"/>')


def dragon(dark: bool) -> str:
    red, dark_red, gold, dark_gold, jade, dark_jade = (("#d8242c", "#8e101c", "#f2b936", "#b87a14", "#2fa57a", "#1b7458") if not dark
                                                       else ("#c41f2a", "#6e0c16", "#e6ab34", "#96620f", "#278a68", "#155a46"))
    o = lin("dragonv", [(0, blend(red, "#ffffff", .16)), (.55, red), (1, dark_red)])
    xs = [258 + k * 49 for k in range(8)]
    o += "".join(dancer(x, k) for k, x in enumerate(xs))
    # what moves: the poles, the tail, the body, then the head over it
    body = "".join(drawn(lambda p, x=x: f"M{x + 7} {n(spine(x + 7, p) + 6)}V426", 'stroke="#7a5230" stroke-width="2.4" stroke-linecap="round"') for x in xs)
    tx, ty = TAIL, spine(TAIL, 0)
    flames = "".join(f'<path d="M{tx + 8} {f(ty + dy)}{d}z" fill="{c}"/>' for dy, d, c in (
        (-3, "q-18 -4 -30 -24q-1 16 6 24q-14 -4 -26 2q16 4 30 10", dark_jade), (3, "q-16 6 -26 24q-2 -14 4 -22q-12 2 -20 -4q14 -2 26 -6", jade), (0, "q-14 -4 -24 -14q2 10 6 14q-4 4 -8 13q12 -6 26 -9", gold)))
    body += riding(TAIL, f'<g><animateTransform attributeName="transform" type="rotate" values="-9 {tx} {f(ty)};11 {tx} {f(ty)};-9 {tx} {f(ty)}" dur="{DUR / 2}s" repeatCount="indefinite"/>{flames}</g>')
    body += drawn(crest, f'fill="{jade}"')
    hem = lambda p: "M" + "L".join(f"{x} {n(spine(x, p) + girth(x) + 2)}" for x in range(TAIL + 10, NECK, 14))  # noqa: E731
    body += drawn(hem, f'stroke="{gold}" stroke-width="7" stroke-dasharray="1.6 1.4" fill="none"')
    body += drawn(band(-1, 1), f'fill="{red}"')
    body += drawn(band(-.98, -.62), 'fill="#fff" opacity=".2"') + drawn(band(.44, 1), f'fill="{gold}"') + drawn(band(.8, 1), f'fill="{dark_gold}" opacity=".55"')
    body += drawn(ribs, f'stroke="{dark_gold}" stroke-width="1.2" fill="none"') + drawn(scales, f'stroke="{dark_red}" stroke-width="1.5" fill="none" stroke-linecap="round"')
    body += riding(NECK, f'<g transform="translate({NECK - 4} {f(spine(NECK, 0) + 2)}) scale(1.12)">{head(red, dark_red, gold, dark_gold, jade, dark_jade)}</g>')
    o += motion(body)
    # the flaming pearl that leads the dance, and the dancer who carries it
    px, py = 702, 348
    flame = "".join(f'<path d="M0 -13q9 -3 10 -13q8 10 1 19z" fill="{c}" transform="rotate({a})"/>' for a, c in ((-60, "#f0602a"), (0, "#ffb02e"), (60, "#f0602a"), (120, "#ffb02e"), (180, "#f0602a"), (240, "#ffb02e")))
    o += motion(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-5 -9;3 -3;0 0" dur="3.2s" repeatCount="indefinite"/><path d="M{px - 4} 428L{px} {py}" stroke="#7a5230" stroke-width="2.4" stroke-linecap="round"/>'
                f'<g transform="translate({px} {py})"><g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="9s" repeatCount="indefinite"/>{flame}</g>'
                f'<circle r="12" fill="url(#pearl)"/><path d="M-6 3a7 7 0 0 1 10 -8M5 -2a6 6 0 0 1 -8 7" stroke="#c8802a" stroke-width="1.4" fill="none" opacity=".7"/><circle cx="-4" cy="-4.5" r="2.6" fill="#fff" opacity=".85"/></g></g>')
    return o + dancer(px - 8, 1, "up", accent="#c8202c")

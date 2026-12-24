"""The rooms of the indoor scenes (birthdays, Epiphany, Candlemas, Thanksgiving): a papered wall over
painted panelling, a boarded floor in perspective, a window whose view is clipped to its panes,
draped curtains on a pole, and a table under a long cloth."""

from __future__ import annotations

import math
import random

import people as PE
from houses import art

import scenery as SC

f, blend, big, nightc = SC.f, SC._blend, SC.big, PE.nightc
X0, W = -360, 720


def defs(dark, top, bottom, warm="#fff2d8") -> str:
    """The sky outside, the light that falls in from the left, and the volume of cloth."""
    shade = lambda i, stops: f'<linearGradient id="{i}" x1="0" y1="0" x2="1" y2="0">' + "".join(  # noqa: E731
        f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>"
    return (SC.lin("outside", [(0, top), (1, bottom)])
            + shade("roomlight", [(0, warm if not dark else "#000", .3), (.55, warm if not dark else "#000", 0), (1, "#000", .14 if not dark else .06)])
            + shade("clothsh", [(0, "#fff", .14), (.5, "#000", 0), (1, "#000", .2)])
            + shade("pleat", [(0, "#000", .3), (.18, "#fff", .16), (.34, "#000", .26), (.52, "#fff", .14), (.68, "#000", .28), (.86, "#fff", .16), (1, "#000", .3)]))


def room(dark, wall, motif, floor, wx, wy, ww, wh, view, panels=True, sprigs=True) -> str:
    """The shell of the room, with its window at (wx, wy, ww, wh); `view` draws what is outside."""
    lite = blend(wall, "#ffffff", .5 if not dark else .12)
    line = blend(wall, "#000000", .22 if not dark else .35)
    o = [f'<path d="M{X0} 0H{W}V384H{X0}z" fill="{big(wall)}"/>']
    if sprigs:  # wallpaper: fine stripes, a sprig between them
        o.append(f'<path d="{"".join(f"M{x} 0v380" for x in range(X0, W, 24))}" stroke="{motif}" stroke-width="1.6"/>')
        dots = "".join(f"M{x} {y}h0M{x - 3} {y + 4}h0M{x + 3} {y + 4}h0" for i, x in enumerate(range(X0 + 12, W, 24)) for y in range(16 + i % 2 * 17, 300, 34))
        o.append(f'<path d="{dots}" stroke="{motif}" stroke-width="2.8" stroke-linecap="round"/>')
    if panels:  # wainscot: a moulded rail, then raised panels
        o.append(f'<path d="M{X0} 306H{W}V384H{X0}z" fill="{lite}"/><path d="M{X0} 303H{W}" stroke="{blend(lite, "#ffffff", .3)}" stroke-width="5"/><path d="M{X0} 306.500H{W}" stroke="{line}" stroke-width="1.4"/>')
        o.append(f'<path d="{"".join(f"M{x} 318h60v42h-60z" for x in range(X0 + 6, W, 72))}" fill="{blend(lite, wall, .35)}" stroke="{line}" stroke-width=".9"/>'
                 f'<path d="{"".join(f"M{x + 59} 319v40h-58" for x in range(X0 + 6, W, 72))}" stroke="{blend(lite, "#ffffff", .5)}" stroke-width="1.2" fill="none"/>')
    o.append(f'<path d="M{X0} 0H{W}V384H{X0}z" fill="url(#roomlight)"/>')
    o.append(boards(dark, floor))
    o.append(f'<path d="M{X0} 370H{W}v12H{X0}z" fill="{lite}"/><path d="M{X0} 370H{W}" stroke="{blend(lite, "#ffffff", .5)}" stroke-width="1.4"/><path d="M{X0} 382.500H{W}" stroke="#000" stroke-width="2" opacity=".22"/>')
    if not dark:  # the sun draws the window on the floor
        o.append("".join(f'<path d="M{f(wx + 60 + k * ww * .4)} {f(400 + j * 22)}h{f(ww * .36)}l14 18h{f(-ww * .38)}z" fill="#fff6d8" opacity=".26" transform="translate({j * 18} 0)"/>' for k in (0, 1) for j in (0, 1, 2)))
    o.append(window(dark, wx, wy, ww, wh, view))
    return "".join(o)


def boards(dark, floor, y0=382, y1=480, vx=240, seed=4) -> str:
    """Floor boards running towards the viewer, each a shade of its own, with staggered joints."""
    r = random.Random(seed)
    tones = [blend(floor, "#ffffff", .08), floor, blend(floor, "#000000", .07), blend(floor, "#000000", .14)]
    joint = blend(floor, "#000000", .38)
    paths, lines = {c: "" for c in tones}, ""
    at = lambda x, y: vx + (x - vx) * (.62 + .38 * (y - y0) / (y1 - y0))  # noqa: E731
    step = 34
    for k in range(-34, 26):
        x = vx + k * step
        cut = y0 + (y1 - y0) * r.uniform(.15, .85)
        for a, b in ((y0, cut), (cut, y1)):
            paths[r.choice(tones)] += f"M{at(x, a):.0f} {a:.0f}H{at(x + step, a):.0f}L{at(x + step, b):.0f} {b:.0f}H{at(x, b):.0f}z"
        lines += f"M{at(x, y0):.0f} {y0}L{at(x, y1):.0f} {y1}M{at(x, cut):.0f} {cut:.0f}H{at(x + step, cut):.0f}"
    return f'<path d="M{X0} {y0}H{W}V{y1}H{X0}z" fill="{big(floor)}"/>' + "".join(f'<path d="{d}" fill="{c}"/>' for c, d in paths.items()) + f'<path d="{lines}" stroke="{joint}" stroke-width=".8" fill="none"/>'


def window(dark, x, y, w, h, view) -> str:
    fr, sh = ("#fbfaf6", "#d4d0c6") if not dark else ("#a8a4b8", "#6e6a80")
    o = (f'<clipPath id="pane"><path d="M{x} {y}h{w}v{h}h{-w}z"/></clipPath><path d="M{x - 9} {y - 9}h{w + 18}v{h + 18}h{-w - 18}z" fill="{fr}"/><path d="M{x} {y}h{w}v{h}h{-w}z" fill="url(#outside)"/>'
         f'<g clip-path="url(#pane)">{view(x, y, w, h)}<path d="M{x + w * .08:.0f} {y + h}L{x + w * .4:.0f} {y}h{w * .12:.0f}L{x + w * .2:.0f} {y + h}z" fill="#fff" opacity="{.16 if not dark else .05}"/></g>')
    bars = f"M{x + w / 2:.0f} {y}v{h}M{x} {y + h * .34:.0f}h{w}M{x} {y + h * .67:.0f}h{w}"
    o += (f'<path d="{bars}" stroke="{sh}" stroke-width="5.4" fill="none"/><path d="{bars}" stroke="{fr}" stroke-width="3.6" fill="none"/>'
          f'<path d="M{x} {y + h}V{y}h{w}" stroke="#000" stroke-width="2.4" opacity=".16" fill="none"/><path d="M{x - 9} {y + h + 9}V{y - 9}h{w + 18}v{h + 18}" stroke="{sh}" stroke-width="1.2" fill="none"/>'
          f'<path d="M{x - 18} {y + h + 5}h{w + 36}v8h{-w - 36}z" fill="{fr}"/><path d="M{x - 18} {y + h + 14}h{w + 36}" stroke="#000" stroke-width="2.4" opacity=".16"/>')
    return o


def curtains(x, y, w, h, c, dark) -> str:
    """Pleated curtains held back by a band, on a turned pole with rings."""
    c = nightc(c, dark)
    pole, d = nightc("#7a5232", dark), blend(c, "#000000", .3)
    o = ""
    for s in (-1, 1):
        e = x - 34 if s < 0 else x + w + 34  # the outer edge
        i, b = e + s * -58, y + h * .66  # inner edge at the top, height of the band
        body = f"M{e} {y - 18}H{i}C{f(i)} {f(y + h * .3)} {f(e - s * 30)} {f(y + h * .5)} {f(e - s * 24)} {f(b)}C{f(e - s * 30)} {f(b + 30)} {f(e - s * 38)} {f(y + h * .9)} {f(e - s * 38)} {f(y + h + 34)}H{f(e)}Q{f(e + s * 4)} {f(b)} {e} {y - 18}z"
        o += (f'<path d="{body}" fill="{c}"/><path d="{body}" fill="url(#pleat)"/>'
              + "".join(f'<path d="M{f(e - s * q)} {y - 16}C{f(e - s * q)} {f(y + h * .3)} {f(e - s * (6 + q * .34))} {f(y + h * .5)} {f(e - s * (4 + q * .34))} {f(b)}S{f(e - s * q * .62)} {f(y + h * .9)} {f(e - s * q * .62)} {f(y + h + 32)}" '
                        f'stroke="{d}" stroke-width="1.3" fill="none" opacity=".55"/>' for q in (12, 24, 36, 48))
              + f'<path d="M{f(e + s * 2)} {f(b - 3)}Q{f(e - s * 14)} {f(b + 6)} {f(e - s * 26)} {f(b - 2)}v6Q{f(e - s * 14)} {f(b + 13)} {f(e + s * 2)} {f(b + 4)}z" fill="{blend(c, "#f2d27a", .6)}"/>')
    rings = "".join(f'<circle cx="{f(px)}" cy="{y - 19}" r="3.2"/>' for s0 in (x - 34, x + w - 24) for px in (s0 + 4, s0 + 20, s0 + 36, s0 + 52))
    return (o + f'<path d="M{x - 48} {y - 22}h{w + 96}" stroke="{pole}" stroke-width="4.6" stroke-linecap="round"/><path d="M{x - 48} {y - 23.4}h{w + 96}" stroke="#fff" stroke-width="1" opacity=".3"/>'
            f'<circle cx="{x - 50}" cy="{y - 22}" r="5" fill="{pole}"/><circle cx="{x + w + 50}" cy="{y - 22}" r="5" fill="{pole}"/><g fill="none" stroke="{blend(pole, "#ffffff", .3)}" stroke-width="1.3">{rings}</g>')


def snowy(dark):
    """A garden under the snow: a bare tree, firs, a white field."""
    def view(x, y, w, h):
        o = ""
        if dark:
            r = random.Random(5)
            o += "".join(f'<circle cx="{f(r.uniform(x, x + w))}" cy="{f(r.uniform(y, y + h * .6))}" r="{f(r.uniform(.4, 1.1))}" fill="#fff"/>' for _ in range(30))
        far, near = ("#dbe6f1", "#f6f9fc") if not dark else ("#4a5a80", "#a9b6d0")
        o += f'<path d="M{x} {f(y + h * .62)}q{f(w * .3)} -16 {f(w * .55)} -4t{f(w * .45)} -6V{y + h}H{x}z" fill="{far}"/>'
        o += art("fir", x + w * .16, y + h * .8, h / 260, dark) + art("fir", x + w * .36, y + h * .74, h / 380, dark)
        o += f'<path d="M{x} {f(y + h * .78)}q{f(w * .4)} -12 {w} 4V{y + h}H{x}z" fill="{near}"/>'
        bark, snow = ("#5c4a40", "#ffffff") if not dark else ("#1c1a28", "#b8c4dc")
        r, wood, cap = random.Random(8), [], []

        def branch(px, py, a, ln, width, depth):
            qx, qy = px + math.cos(a) * ln, py + math.sin(a) * ln
            wood.append((width, f"M{f(px)} {f(py)}L{f(qx)} {f(qy)}"))
            if 0 < depth < 4:
                cap.append(f"M{f(px)} {f(py - width * .4)}L{f(qx)} {f(qy - width * .4)}")
            if depth < 5:
                for da in (-.5, .06, .46) if depth < 3 else (-.36, .34):
                    branch(qx, qy, a + da + r.uniform(-.14, .14), ln * r.uniform(.6, .78), width * .62, depth + 1)
        branch(x + w * .72, y + h * .84, -math.pi / 2, h * .26, h * .042, 0)
        widths: dict[float, str] = {}
        for width, d in wood:
            widths[round(width, 1)] = widths.get(round(width, 1), "") + d
        o += "".join(f'<path d="{d}" stroke="{bark}" stroke-width="{k}" stroke-linecap="round"/>' for k, d in widths.items())
        return o + f'<path d="{"".join(cap)}" stroke="{snow}" stroke-width="1.1" stroke-linecap="round"/><path d="M{f(x + w * .62)} {f(y + h * .85)}q{f(w * .1)} -7 {f(w * .2)} 0z" fill="{near}"/>'
    return view


def fall(dark):
    """A lawn under two trees in autumn colors, a hill behind them."""
    def view(x, y, w, h):
        hill, lawn = ("#c9a46e", "#9aa24e") if not dark else ("#33283a", "#1c261e")
        o = f'<path d="M{x} {f(y + h * .66)}q{f(w * .4)} -26 {w} -8V{y + h}H{x}z" fill="{hill}"/><path d="M{x} {f(y + h * .8)}q{f(w * .5)} -12 {w} 0V{y + h}H{x}z" fill="{lawn}"/>'
        o += art("gold", x + w * .22, y + h * .84, h / 270, dark) + art("maple", x + w * .72, y + h * .9, h / 280, dark)
        r = random.Random(3)
        litter = "".join(f"M{f(r.uniform(x, x + w))} {f(r.uniform(y + h * .84, y + h))}h2" for _ in range(50))
        return o + f'<path d="{litter}" stroke="{"#d8702a" if not dark else "#6a3a1c"}" stroke-width="2" stroke-linecap="round"/>'
    return view


def garden(dark):
    """A lawn, a cherry tree in bloom and a hedge, under the sun or the moon."""
    def view(x, y, w, h):
        o = ""
        if dark:
            r = random.Random(141)
            o += "".join(f'<circle cx="{f(r.uniform(x, x + w))}" cy="{f(r.uniform(y, y + h * .5))}" r="{f(r.uniform(.4, 1.2))}" fill="#fff"/>' for _ in range(24)) + f'<circle cx="{x + 34}" cy="{y + 32}" r="12" fill="#f6ecc8"/>'
        far, lawn, bush = ("#a9d29a", "#7dbb63", "#4f8f45") if not dark else ("#1f3a34", "#203a28", "#183020")
        o += f'<path d="M{x} {f(y + h * .64)}q{f(w * .35)} -26 {w} -6V{y + h}H{x}z" fill="{far}"/>'
        o += "".join(f'<ellipse cx="{f(x + w * k / 6)}" cy="{f(y + h * .74)}" rx="{f(w * .11)}" ry="{f(h * .07)}" fill="{bush}"/>' for k in range(7))
        return o + f'<path d="M{x} {f(y + h * .76)}q{f(w * .5)} -8 {w} 2V{y + h}H{x}z" fill="{lawn}"/>' + art("cherry", x + w * .72, y + h * .9, h / 270, dark)
    return view


def table(x0, x1, y, cloth, dark, hang=78, band=None) -> str:
    """A table under a long cloth: the top seen slightly from above, deep folds in the drop, a hem."""
    c = nightc(cloth, dark, .2)
    d, hi, w = blend(c, "#000000", .16), blend(c, "#ffffff", .3), x1 - x0
    n = max(4, round(w / 26))
    step = w / n
    hem = "".join(f"q{f(-step / 2)} {5 if k % 2 else 2} {f(-step)} 0" for k in range(n))
    folds = "".join(f"M{f(x0 + (k + .5) * step - 3)} {y + 2}q{f(-2 + k % 3)} {hang * .5:.0f} {f(-6 + k % 2 * 3)} {hang}h{f(8 + k % 3 * 2)}q-3 {-hang * .5:.0f} -2 {-hang}z" for k in range(n))
    o = (f'<ellipse cx="{f((x0 + x1) / 2)}" cy="{y + hang + 22}" rx="{f(w * .54)}" ry="9" fill="#000" opacity=".2"/><path d="M{x0 + 12} {y + hang - 6}v28M{x1 - 12} {y + hang - 6}v28" stroke="{nightc("#5e3c24", dark)}" stroke-width="7"/>'
         f'<path d="M{x0} {y}h{w}l5 {hang}{hem}z" fill="{c}"/><path d="{folds}" fill="{d}" opacity=".55"/><path d="M{x0} {y}h{w}l5 {hang}h{-w - 5}z" fill="url(#clothsh)"/>')
    if band:
        o += f'<path d="M{x0} {y + hang - 9}h{w + 4}" stroke="{nightc(band, dark)}" stroke-width="3" opacity=".85"/>'
    return o + f'<path d="M{x0 - 10} {y - 14}h{w + 20}l-10 14h{-w}z" fill="{hi}"/><path d="M{x0} {y}h{w}" stroke="{blend(c, "#ffffff", .6)}" stroke-width="1.4"/>'

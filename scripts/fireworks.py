"""Firework shells: peonies, chrysanthemums, palms and willows."""

from __future__ import annotations

import math

from scenery import _blend as mix
from scenery import f, motion


def burst(r, i, x, y, rr, n, kind, c, c2, dl, still):
    """A shell bursting: tapering trails that thin out towards the heart, glowing heads, a second
    colour inside, all drooping under gravity — irregular, as real ones are."""
    faint, body, heads, core, inner = [], [], [], [], []
    droop = rr * {"willow": .75, "palm": .4}.get(kind, .14)
    rings = [(1, n)] + ([(.68, round(n * .8)), (.38, round(n * .5))] if kind in ("peony", "chrys") else [])
    for q, m in rings:
        off = r.uniform(0, 6)
        for j in range(m):
            a = off + j * 2 * math.pi / m + r.uniform(-.07, .07)
            ln = rr * q * r.uniform(.88, 1.05)
            ex, ey = math.cos(a) * ln, math.sin(a) * ln * .97
            g = droop * q * q
            pt = lambda t: (ex * t, ey * t + g * t * t)  # noqa: B023,E731
            p0, p1, p2 = pt(.03), pt(.55), pt(.98)
            ctl = pt(.75)
            if q == 1 or kind == "chrys":
                faint.append(f"M{f(p0[0])} {f(p0[1])}L{f(p1[0])} {f(p1[1])}")
                body.append(f"M{f(p1[0])} {f(p1[1])}Q{f(ctl[0])} {f(ctl[1])} {f(p2[0])} {f(p2[1])}")
                heads.append(f"M{f(p2[0])} {f(p2[1])}h.1")
            else:
                a1 = pt(.72)
                inner.append(f"M{f(a1[0])} {f(a1[1])}L{f(p2[0])} {f(p2[1])}")
                core.append(f"M{f(p2[0])} {f(p2[1])}h.1")
    glit = "".join(f"M{f(math.cos(a) * d)} {f(math.sin(a) * d * .95 + droop * (d / rr) ** 2)}h.1" for a, d in ((r.uniform(0, 6.28), rr * r.uniform(.3, 1.12)) for _ in range(26)))
    white = mix(c, "#ffffff", .7)
    dash = ' stroke-dasharray="1.5 2.2"' if kind in ("willow", "palm") else ""
    g = (f'<g fill="none" stroke-linecap="round"><path d="{"".join(faint)}" stroke="{c}" stroke-width=".55" opacity=".6"/><path d="{"".join(body)}" stroke="{c}" stroke-width="1.25"{dash}/>'
         f'<path d="{"".join(body)}" stroke="{white}" stroke-width=".45"/><path d="{"".join(heads)}" stroke="{white}" stroke-width="2.1"/>'
         + (f'<path d="{"".join(inner)}" stroke="{c2}" stroke-width="1"/><path d="{"".join(core)}" stroke="{mix(c2, "#ffffff", .55)}" stroke-width="1.8"/>' if inner else "")
         + f'<path d="{glit}" stroke="{white}" stroke-width="1.1" opacity=".8"/></g>')
    return motion(f'<g transform="translate({x} {y})">'
                  f'<path d="M0 {330 - y}Q4 {(330 - y) // 2} 0 0" stroke="{c}" stroke-width="1.5" stroke-dasharray="1 5" stroke-linecap="round" fill="none" opacity="0">'
                  f'<animate attributeName="opacity" values="0;0.8;0;0" keyTimes="0;0.15;0.25;1" dur="3.8s" begin="-{dl}s" repeatCount="indefinite"/></path>'
                  f'<g opacity="{still}"><animateTransform attributeName="transform" type="scale" values="0.1;0.1;1;1.08" keyTimes="0;0.25;0.5;1" dur="3.8s" begin="-{dl}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.25;0.4;1" dur="3.8s" begin="-{dl}s" repeatCount="indefinite"/>{g}</g></g>')

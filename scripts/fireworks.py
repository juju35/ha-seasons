"""Firework shells: peonies, chrysanthemums, palms and willows."""

from __future__ import annotations

import math

from scenery import _blend as mix
from scenery import f, motion


LIFE = {"peony": 2.1, "chrys": 2.6, "palm": 2.9, "willow": 3.8}  # seconds a shell glows after it breaks
RISE = 1.2  # seconds of climb


def burst(r, i, x, y, rr, n, kind, c, c2, dl, still):
    """A shell, from launch to embers. A spark climbs and slows down; the shell breaks in a flash, its
    stars shoot out fast and are held back by the air; they burn out from the heart outwards while
    they sink, and the last embers crackle. Each shell has a rhythm of its own and breaks at another
    place each time, so the sky never repeats itself at a glance."""
    trails, heads, core, inner = [], [], [], []
    droop = rr * {"willow": .75, "palm": .4}.get(kind, .14)
    rings = [(1, n)] + ([(.68, round(n * .8)), (.38, round(n * .5))] if kind in ("peony", "chrys") else [])
    for q, m in rings:
        off = r.uniform(0, 6)
        for j in range(m):
            a = off + j * 2 * math.pi / m + r.uniform(-.09, .09)
            ln = rr * q * r.uniform(.8, 1.06)
            ex, ey = math.cos(a) * ln, math.sin(a) * ln * .97
            g = droop * q * q
            pt = lambda t: (ex * t, ey * t + g * t * t)  # noqa: B023,E731
            p0, p2 = pt(.04 if kind != "peony" else .5), pt(.98)
            ctl = (p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2 - g * .2
            line = f"M{f(p0[0])} {f(p0[1])}Q{f(ctl[0])} {f(ctl[1])} {f(p2[0])} {f(p2[1])}"
            if q == 1 or kind == "chrys":
                trails.append(line)
                heads.append(f"M{f(p2[0])} {f(p2[1])}h.1")
            else:
                inner.append(line)
                core.append(f"M{f(p2[0])} {f(p2[1])}h.1")
    glit = "".join(f"M{f(math.cos(a) * d)} {f(math.sin(a) * d * .95 + droop * (d / rr) ** 2)}h.1" for a, d in ((r.uniform(0, 6.28), rr * r.uniform(.35, 1.1)) for _ in range(30)))
    white = mix(c, "#ffffff", .7)
    life = LIFE[kind]
    period = life + RISE + 1.4 + (i * 1.37) % 2.3
    clock = f'dur="{f(period)}s" begin="-{f((dl * 2.3 + i * .9) % period)}s" repeatCount="indefinite"'

    def at(*seconds):
        return 'keyTimes="' + ";".join(f"{min(t / period, 1):.3f}".rstrip("0").rstrip(".") for t in seconds) + '"'

    def fire(uid, tone, tip):
        """The paint of the trails: bright at the tip, burning out from the heart."""
        burn = at(0, RISE + .4, RISE + life, period)
        return (f'<radialGradient id="{uid}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{f(rr * 1.12)}">'
                f'<stop offset="0" stop-color="{tone}" stop-opacity="0"><animate attributeName="offset" values="0;0;.8;.8" {burn} {clock}/></stop>'
                f'<stop offset=".45" stop-color="{tone}" stop-opacity=".85"><animate attributeName="offset" values=".2;.2;.95;.95" {burn} {clock}/></stop>'
                f'<stop offset="1" stop-color="{tip}"/></radialGradient>')

    dash = ' stroke-dasharray="1.6 1.9"' if kind in ("willow", "palm") else ""
    wide = {"palm": 1.9, "willow": 1.1}.get(kind, 1.2)
    stars = (f'<path d="{"".join(trails)}" stroke="url(#fw{i})" stroke-width="{wide}"{dash}/><path d="{"".join(heads)}" stroke="{white}" stroke-width="2"/>'
             + (f'<path d="{"".join(inner)}" stroke="url(#fx{i})" stroke-width="1"/><path d="{"".join(core)}" stroke="{mix(c2, "#ffffff", .55)}" stroke-width="1.7"/>' if inner else ""))
    embers = (f'<path d="{glit}" stroke="{white}" stroke-width="1.1" opacity=".8"><animate attributeName="opacity" values=".9;.1;.7;0;1;.2;.9" dur=".{37 + i * 6}s" repeatCount="indefinite"/></path>')
    grow = (f'<animateTransform attributeName="transform" type="scale" values=".03;.03;.8;1;1.03;1.03" {at(0, RISE, RISE + .45, RISE + 1.3, RISE + life, period)} '
            f'calcMode="spline" keySplines="0 0 1 1;.1 .7 .4 1;.2 .5 .5 1;0 0 1 1;0 0 1 1" {clock}/>')
    sink = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 {f(rr * (.34 if kind == "willow" else .2))};0 0" {at(0, RISE + .5, RISE + life, period)} '
            f'calcMode="spline" keySplines="0 0 1 1;.5 0 .9 .8;0 0 1 1" {clock}/>')
    glow = (f'<animate attributeName="opacity" values="0;0;1;1;.75;.35;.5;0;0" {at(0, RISE - .02, RISE, RISE + life * .5, RISE + life * .7, RISE + life * .82, RISE + life * .88, RISE + life, period)} {clock}/>')
    climb, lean = 330 - y, r.uniform(-14, 14)
    comet = (f'<g opacity="0"><animate attributeName="opacity" values="0;.9;.8;0;0" {at(0, .05, RISE * .7, RISE, period)} {clock}/>'
             f'<animateTransform attributeName="transform" type="translate" values="{f(lean)} {climb};0 0;0 0" {at(0, RISE, period)} calcMode="spline" keySplines=".1 .5 .5 1;0 0 1 1" {clock}/>'
             f'<path d="M0 4q.8 8 -.3 16" stroke="{c}" stroke-width="1" opacity=".5" stroke-dasharray="2 1.5"/><path d="M0 0v5" stroke="{white}" stroke-width="1.7"/></g>')
    flash = (f'<circle r="{f(rr * .4)}" fill="url(#fg{i})" opacity="0"><animate attributeName="opacity" values="0;0;1;0;0" {at(0, RISE - .03, RISE + .03, RISE + .3, period)} {clock}/></circle>')
    spots = [(x, y)] + [(x + r.uniform(-24, 24), y + r.uniform(-10, 16)) for _ in range(2)]
    move = (f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" values="{";".join(f"{f(a)} {f(b)}" for a, b in spots)}" '
            + clock.replace(f'dur="{f(period)}s"', f'dur="{f(float(f(period)) * 3)}s"') + '/>')
    return motion(fire(f"fw{i}", c, white) + (fire(f"fx{i}", c2, mix(c2, "#ffffff", .5)) if inner else "")
                  + f'<radialGradient id="fg{i}"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="{white}" stop-opacity=".6"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                  f'<g transform="translate({x} {y})" fill="none" stroke-linecap="round">{move}{comet}{flash}<g opacity="{still}">{glow}<g>{sink}<g transform="scale(1)">{grow}{stars}{embers}</g></g></g></g>')

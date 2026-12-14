"""Scenery of the calendar holidays: Saint Nicholas' Day, Saint Lucy's Day, Epiphany, Candlemas,
Carnival, May Day, Mother's Day, Father's Day, the Fête de la Musique, Bastille Day, back to school,
Oktoberfest, Thanksgiving, the Day of the Dead and Holi.

Built like festivals.py on the helpers of scenery.py: every moving part is wrapped in `motion()`,
scenes span X0 = -360 to 720 and their subject sits right of the cards (x 440..715) and on the
ground band. Rendered realistically: one light source (from the left by day), volume from
gradients, long soft shadows, people drawn with adult or child proportions by `figure()`.
"""

from __future__ import annotations

import math
import random

import festivals as FE
import scenery as SC

lin, cloud, stars, conifer, blend = SC.lin, SC.cloud, SC.stars, SC.conifer, SC._blend
svg, motion, big = SC.svg, SC.motion, SC.big
F, sky, ridge, haze, sway, falling, cord, curve_pts = FE.F, FE.sky, FE.ridge, FE.haze, FE.sway, FE.falling, FE.cord, FE.curve_pts
SKINS, HAIRS, FLAMES, flame, fairy, bunting = FE.SKINS, FE.HAIRS, FE.FLAMES, FE.flame, FE.fairy, FE.bunting
town_house, street_lamp = FE.town_house, FE.street_lamp



# --------------------------------------------------------------------------------------- Saint Nicholas
# Realistic rendering: every figure is lit from the left (low winter sun, or the town lights at
# night), shaded with gradients for volume, and casts a long blue shadow on the snow to the right.
GOLD = [(0, "#8a6418"), (.25, "#f2d27a"), (.5, "#c9982e"), (.75, "#f6e2a0"), (1, "#9a7020")]


def nightc(c, dark, t=.28):
    """A color as seen at night: pulled toward the blue of the sky."""
    return blend(c, "#141a40", t) if dark else c


def cast_shadow(x, foot, w, ln, dark):
    """A long shadow on the snow, cast to the right, tapering and fading with distance."""
    return (f'<path d="M{F(x - w / 2)} {F(foot)}Q{F(x)} {F(foot - 2)} {F(x + w / 2)} {F(foot)}L{F(x + w / 2 + ln)} {F(foot + 4)}'
            f'Q{F(x + ln * .5)} {F(foot + 8)} {F(x - w / 2)} {F(foot + 2)}z" fill="url(#snshadow)" opacity="{.45 if dark else .55}"/>')


def basilica(cx, base, dark):
    """A Lorraine pilgrimage basilica: two square towers with buttresses, louvred belfries and slate
    bell-shaped domes with lanterns; between them a gabled nave with a traceried rose window, tall
    pointed windows and a deep portal with archivolts. Ashlar courses, snow on every ledge."""
    stone, stone_l = (("#c4b6a2", "#d8ccb8") if not dark else ("#2c3050", "#3a3e5e"))
    shade = blend(stone, "#000000", .25)
    slate = "#4a5262" if not dark else "#10142a"
    snow = "#f6f8fc" if not dark else "#c8d2e6"
    glass = ("#3a4458", "#4a5670") if not dark else ("#ffb84a", "#e0603a")
    o = ""
    # nave and gable
    o += f'<path d="M{cx - 32} {base - 78}l32-30 32 30z" fill="{slate}"/><path d="M{cx - 34} {base - 77}l34-33 34 33-4 1-30-27-30 27z" fill="{snow}"/>'
    o += f'<rect x="{cx - 32}" y="{base - 78}" width="64" height="78" fill="url(#stonev)"/>'
    o += "".join(f'<path d="M{cx - 32} {base - 78 + k * 6}h64" stroke="{shade}" stroke-width=".5" opacity=".5"/>' for k in range(13))
    o += "".join(f'<path d="M{cx - 32 + (k % 2) * 6 + m * 12} {base - 78 + k * 6}v6" stroke="{shade}" stroke-width=".4" opacity=".4"/>' for k in range(13) for m in range(5))
    # rose window with tracery
    ry = base - 58
    o += f'<circle cx="{cx}" cy="{ry}" r="13" fill="{stone_l}"/><circle cx="{cx}" cy="{ry}" r="11" fill="{glass[0]}"/>'
    if dark:
        o += "".join(f'<path d="M{cx} {ry}l{F(10.5 * math.cos(k * math.pi / 6))} {F(10.5 * math.sin(k * math.pi / 6))}a10.5 10.5 0 0 1 '
            f'{F(10.5 * (math.cos((k + 1) * math.pi / 6) - math.cos(k * math.pi / 6)))} {F(10.5 * (math.sin((k + 1) * math.pi / 6) - math.sin(k * math.pi / 6)))}z"'
                     f' fill="{["#ffb84a", "#e0603a", "#5a8ae0", "#ffd86a"][k % 4]}"/>' for k in range(12))
    o += "".join(f'<path d="M{cx} {ry}l{F(11 * math.cos(k * math.pi / 6))} {F(11 * math.sin(k * math.pi / 6))}" stroke="{stone_l}" stroke-width="1.1"/>' for k in range(12))
    o += f'<circle cx="{cx}" cy="{ry}" r="3" fill="{stone_l}"/><circle cx="{cx}" cy="{ry}" r="7" fill="none" stroke="{stone_l}" stroke-width="1"/><path d="M{cx - 15} {ry + 15}h30" stroke="{snow}" stroke-width="2"/>'
    # portal: archivolts, tympanum, wooden doors
    o += f'<path d="M{cx - 15} {base}v-20q15-22 30 0v20z" fill="{shade}"/>'
    o += "".join(f'<path d="M{cx - 15 + k * 2.5} {base}v-{20 - k}q{15 - k * 2.5} {-22 + k * 2.8} {30 - k * 5} 0v{20 - k}" stroke="{stone_l if k % 2 else stone}" stroke-width="1.6" fill="none"/>' for k in range(4))
    o += f'<path d="M{cx - 7} {base}v-15h14v15z" fill="{"#5a3a22" if not dark else "#241812"}"/><path d="M{cx} {base}v-15M{cx - 7} {base - 9}h14" stroke="#000" stroke-width=".6" opacity=".4"/>'
    if dark:
        o += f'<path d="M{cx - 6} {base}v-1h12v1z" fill="#ffb84a"/>'
    # towers
    for tx in (cx - 52, cx + 32):
        o += f'<rect x="{tx}" y="{base - 132}" width="20" height="132" fill="url(#stonev)"/>'
        o += "".join(f'<path d="M{tx} {base - 132 + k * 6}h20" stroke="{shade}" stroke-width=".5" opacity=".5"/>' for k in range(22))
        o += f'<path d="M{tx - 2} {base}v-60l2-4v64zM{tx + 22} {base}v-60l-2-4v64z" fill="{shade}"/>'
        o += "".join(f'<path d="M{tx - 2} {base - 132 + k * 33}h24v3h-24z" fill="{stone_l}"/><path d="M{tx - 2} {base - 133 + k * 33}h24" stroke="{snow}" stroke-width="1.6"/>' for k in range(4))
        # tall lancets, then the belfry with louvres
        o += f'<path d="M{tx + 7} {base - 48}v-22q3-6 6 0v22z" fill="{glass[0]}"/><path d="M{tx + 7} {base - 84}v-14q3-6 6 0v14z" fill="{glass[0]}"/>'
        o += f'<path d="M{tx + 5} {base - 106}v-18q5-8 10 0v18z" fill="{"#1a1e2a" if not dark else "#080a18"}"/>'
        o += "".join(f'<path d="M{tx + 5} {base - 120 + k * 3}h10" stroke="{stone}" stroke-width="1"/>' for k in range(5))
        # slate dome: a bell shape with ribs, a lantern, a cross
        d = f"M{tx - 2} {base - 132}c0-10 4-12 8-16c3-3 4-6 4-9c0 3 1 6 4 9c4 4 8 6 8 16z"
        o += f'<path d="{d}" fill="{slate}"/><path d="{d}" fill="url(#domeh)"/>'
        o += "".join(f'<path d="M{tx + 10} {base - 157}q{(k - 2) * 3} 10 {(k - 2) * 5.5} 25" stroke="#000" stroke-width=".5" fill="none" opacity=".35"/>' for k in range(5))
        o += f'<path d="M{tx} {base - 134}q2-8 7-12" stroke="{snow}" stroke-width="2.2" fill="none" stroke-linecap="round"/><path d="M{tx - 3} {base - 132}h26" stroke="{snow}" stroke-width="2"/>'
        o += (f'<rect x="{tx + 7}" y="{base - 166}" width="6" height="9" fill="{stone}"/><path d="M{tx + 8} {base - 164}v5M{tx + 12} {base - 164}v5" stroke="{shade}" stroke-width=".8"/>'
              f'<path d="M{tx + 6} {base - 166}q4-6 8 0z" fill="{slate}"/><path d="M{tx + 10} {base - 170}v-12M{tx + 6} {base - 177}h8" stroke="{"#7a6a4a" if not dark else "#5a5040"}" stroke-width="1.4"/>')
    return o


def gingerbread_heart(x, y, s):
    """A pain d'épices heart: glazed brown with a darker baked edge, piped white icing, sugar dots."""
    d = (f"M{F(x)} {F(y + 7 * s)}c{F(-9 * s)} {F(-6 * s)} {F(-10 * s)} {F(-14 * s)} {F(-5 * s)} {F(-15 * s)}c{F(3 * s)} 0 {F(5 * s)} {F(3 * s)} "
         f"{F(5 * s)} {F(4 * s)}c0 {F(-1 * s)} {F(2 * s)} {F(-4 * s)} {F(5 * s)} {F(-4 * s)}c{F(5 * s)} {F(1 * s)} {F(4 * s)} {F(9 * s)} {F(-5 * s)} {F(15 * s)}z")
    return (f'<path d="{d}" fill="#7a4018"/><path d="{d}" fill="#b06a30" transform="translate({F(x)} {F(y)}) scale(.9) translate({F(-x)} {F(-y)})"/><path d="{d}" fill="none" stroke="#fff8ee" '
        f'stroke-width="{F(.8 * s)}" stroke-dasharray="{F(1.2 * s)} {F(.6 * s)}" transform="translate({F(x)} {F(y)}) scale(.72) translate({F(-x)} {F(-y)})"/><path d="M{F(x - 3 * s)} {F(y - 3 * s)}q{F(3 * s)} {F(3 * s)} '
        f'{F(6 * s)} 0" stroke="#fff8ee" stroke-width="{F(.7 * s)}" fill="none"/><circle cx="{F(x - 2.4 * s)}" cy="{F(y + 1.2 * s)}" r="{F(.9 * s)}" fill="#c8202a"/><circle cx="{F(x + 2.4 * s)}" '
        f'cy="{F(y + 1.2 * s)}" r="{F(.9 * s)}" fill="#2a7a3a"/><path d="M{F(x - 6 * s)} {F(y - 5 * s)}q{F(1 * s)} {F(-2 * s)} {F(3 * s)} {F(-2 * s)}" stroke="#fff" stroke-width="{F(.6 * s)}" fill="none" opacity=".5"/>')


def mandarin(x, y, r):
    return (f'<circle cx="{F(x)}" cy="{F(y)}" r="{F(r)}" fill="url(#mand)"/><circle cx="{F(x - r * .35)}" cy="{F(y - r * .35)}" r="{F(r * .22)}" fill="#fff" '
        f'opacity=".4"/><path d="M{F(x)} {F(y - r)}q{F(r * .6)} {F(-r * .8)} {F(r * 1.2)} {F(-r * .5)}q{F(-r * .5)} {F(r * .4)} {F(-r * 1.2)} {F(r * .5)}z" fill="#2f6a2a"/>')


def paper_lantern(hx, hy, s, lit, i):
    """A child's procession lantern: a stick, a wire and a pleated paper lantern that swings."""
    o = f'<path d="M{F(hx)} {F(hy)}l{F(12 * s)} {F(-14 * s)}" stroke="#6a4a2a" stroke-width="{F(1.1 * s)}" stroke-linecap="round"/>'
    tx, ty = hx + 12 * s, hy - 14 * s
    w, h = 6 * s, 13 * s
    pleats = "".join(f'<path d="M{F(tx - w)} {F(ty + 5 * s + h * k / 6)}q{F(w)} {F(1.2 * s)} {F(2 * w)} 0" stroke="#c86a1a" stroke-width="{F(.4 * s)}" fill="none" opacity=".6"/>' for k in range(1, 6))
    body = (f'<path d="M{F(tx)} {F(ty)}v{F(4 * s)}" stroke="#2a2a2a" stroke-width="{F(.5 * s)}"/><path d="M{F(tx - w)} {F(ty + 5 * s)}h{F(2 * w)}q{F(2.4 * s)} '
        f'{F(h / 2)} 0 {F(h)}h{F(-2 * w)}q{F(-2.4 * s)} {F(-h / 2)} 0 {F(-h)}z" fill="url(#{"lanon" if lit else "lanoff"})"/>' + pleats +
            f'<path d="M{F(tx - w)} {F(ty + 4.4 * s)}h{F(2 * w)}v{F(1.4 * s)}h{F(-2 * w)}zM{F(tx - w)} {F(ty + 4.6 * s + h)}h{F(2 * w)}v{F(1.4 * s)}h{F(-2 * w)}z" fill="#a8302a"/>'
            f'<path d="M{F(tx)} {F(ty + 8 * s)}l{F(1.2 * s)} {F(2.4 * s)} {F(2.6 * s)} {F(.3 * s)}-{F(1.9 * s)} {F(1.7 * s)} {F(.6 * s)} {F(2.6 * s)}-{F(2.5 * s)}-{F(1.4 * s)}-{F(2.5 * s)} '
            f'{F(1.4 * s)} {F(.6 * s)}-{F(2.6 * s)}-{F(1.9 * s)}-{F(1.7 * s)} {F(2.6 * s)}-{F(.3 * s)}z" fill="{"#fff6c8" if lit else "#fff4e0"}" opacity=".85"/>'
            f'<path d="M{F(tx + w * .5)} {F(ty + 6 * s)}q{F(1.8 * s)} {F(h / 2)} 0 {F(h - 1 * s)}" stroke="#000" stroke-width="{F(1.6 * s)}" fill="none" opacity=".12"/>')
    return o + motion(f'<g>{sway(tx, ty, 7, 2.6 + i * .3, i * .5)}{body}</g>')


def kid(x, foot, h, coat, pants, knit, skin, hair, pose, hold=None, dark=False, girl=False):
    """A child in winter clothes: quilted parka, knitted bonnet with a pompom and a scarf, mittens,
    snow boots with a fur cuff. Lit from the left. `pose`: up (right hand raised) or out (held out)."""
    s = h / 70
    X = lambda v: F(x + v * s)  # noqa: E731
    Y = lambda v: F(foot + v * s)  # noqa: E731
    coat_d, pants_d, knit_d = blend(coat, "#000000", .3), blend(pants, "#000000", .3), blend(knit, "#000000", .3)
    coat_l = blend(coat, "#ffffff", .22)
    o = cast_shadow(x, foot, 16 * s, 44 * s, dark)
    # boots, snow trousers
    for bx in (-6, 2):
        o += (f'<path d="M{X(bx - 1)} {Y(0)}v{F(-9 * s)}h{F(8 * s)}v{F(6 * s)}q{F(3 * s)} 0 {F(3 * s)} {F(3 * s)}z" fill="#3a2a22"/><path d="M{X(bx - 1.5)} '
              f'{Y(-9)}h{F(9 * s)}v{F(2.6 * s)}h{F(-9 * s)}z" fill="#ece4d6"/><path d="M{X(bx - 1)} {Y(-.8)}h{F(11 * s)}" stroke="#1a1410" stroke-width="{F(1.6 * s)}"/>')
    o += f'<path d="M{X(-8)} {Y(-30)}h{F(16 * s)}l{F(.5 * s)} {F(22 * s)}h{F(-7 * s)}l{F(-1.5 * s)} {F(-14 * s)}l{F(-1.5 * s)} {F(14 * s)}h{F(-7 * s)}z" fill="{pants}"/>'
    o += (f'<path d="M{X(-8)} {Y(-30)}h{F(4 * s)}l{F(-1 * s)} {F(22 * s)}h{F(-3.5 * s)}z" fill="{pants_d}" opacity=".7"/><path d="M{X(-4.5)} '
          f'{Y(-20)}q{F(2 * s)} {F(1 * s)} {F(3 * s)} 0M{X(2)} {Y(-22)}q{F(2 * s)} {F(1 * s)} {F(3 * s)} 0" stroke="{pants_d}" stroke-width="{F(.6 * s)}" fill="none"/>')
    # parka: quilted, zipped, with a hem band; shading from the right
    body = f"M{X(-11)} {Y(-49)}q{F(11 * s)} {F(-4 * s)} {F(22 * s)} 0l{F(3.5 * s)} {F(24 * s)}q{F(-14.5 * s)} {F(4 * s)} {F(-29 * s)} 0z"
    o += f'<path d="{body}" fill="{coat}"/><path d="M{X(3)} {Y(-51)}q{F(5 * s)} 0 {F(8 * s)} {F(2 * s)}l{F(3.5 * s)} {F(24 * s)}q{F(-5 * s)} {F(2 * s)} {F(-9 * s)} {F(2 * s)}z" fill="{coat_d}" opacity=".45"/>'
    o += f'<path d="M{X(-9)} {Y(-49)}q{F(3 * s)} {F(10 * s)} {F(-2 * s)} {F(22 * s)}" stroke="{coat_l}" stroke-width="{F(2 * s)}" fill="none" opacity=".6"/>'
    o += "".join(f'<path d="M{X(-12 + k * .5)} {Y(-43 + k * 6)}q{F((12 - k * .5) * s)} {F(2.5 * s)} {F((24 - k) * s)} 0" stroke="{coat_d}" stroke-width="{F(.7 * s)}" fill="none"/>' for k in range(3))
    o += f'<path d="M{X(0)} {Y(-50)}v{F(26 * s)}" stroke="{coat_d}" stroke-width="{F(1 * s)}"/><path d="M{X(-13.5)} {Y(-26)}q{F(13.5 * s)} {F(3.6 * s)} {F(27 * s)} 0v{F(2.4 * s)}q{F(-13.5 * s)} {F(3.6 * s)} {F(-27 * s)} 0z" fill="{coat_d}"/>'
    # arms: puffy sleeves, cuffs, mittens
    def sleeve(sx, sy, ex, ey):
        return (f'<path d="M{F(sx)} {F(sy)}L{F(ex)} {F(ey)}" stroke="{coat}" stroke-width="{F(6.4 * s)}" stroke-linecap="round"/><path d="M{F(sx)} {F(sy)}L{F(ex)} {F(ey)}" stroke="{coat_d}" stroke-width="{F(6.4 * s)}" '
            f'stroke-linecap="round" stroke-dasharray="{F(.6 * s)} {F(5 * s)}" opacity=".6"/><circle cx="{F(ex)}" cy="{F(ey)}" '
            f'r="{F(3 * s)}" fill="{knit}"/><circle cx="{F(ex - .8 * s)}" cy="{F(ey - .8 * s)}" r="{F(1 * s)}" fill="#fff" opacity=".25"/>')
    o += sleeve(x - 10 * s, foot - 46 * s, x - 12 * s, foot - 28 * s)
    hand = (x + 14 * s, foot - 64 * s) if pose == "up" else (x + 19 * s, foot - 46 * s)
    o += sleeve(x + 10 * s, foot - 46 * s, *hand)
    if hold:
        o += hold(*hand, s)
    # scarf, wrapped with a hanging end and fringe
    o += (f'<path d="M{X(-7)} {Y(-53)}q{F(7 * s)} {F(4 * s)} {F(14 * s)} 0v{F(4 * s)}q{F(-7 * s)} {F(4 * s)} {F(-14 * s)} 0z" fill="{knit}"/>'
          f'<path d="M{X(-5)} {Y(-49)}l{F(-2 * s)} {F(13 * s)}h{F(5 * s)}l{F(1 * s)} {F(-12 * s)}z" fill="{knit_d}"/>'
          f'<path d="M{X(-6.6)} {Y(-38)}h{F(5 * s)}M{X(-6.6)} {Y(-44)}h{F(5 * s)}" stroke="#fff" stroke-width="{F(1 * s)}" opacity=".7"/>'
          + "".join(f'<path d="M{X(-7 + k * 1.2)} {Y(-36)}v{F(2 * s)}" stroke="{knit_d}" stroke-width="{F(.6 * s)}"/>' for k in range(5)))
    # head: hair, face, ears under the bonnet
    hy = foot - 60 * s
    if girl:
        o += f'<path d="M{X(-7)} {F(hy - 2 * s)}q{F(-2 * s)} {F(12 * s)} {F(1 * s)} {F(16 * s)}h{F(12 * s)}q{F(3 * s)} {F(-4 * s)} {F(1 * s)} {F(-16 * s)}z" fill="{hair}"/>'
    o += f'<ellipse cx="{F(x)}" cy="{F(hy)}" rx="{F(7 * s)}" ry="{F(8 * s)}" fill="url(#kskin{SKINS.index(skin)})"/>'
    o += (f'<ellipse cx="{F(x - 2.6 * s)}" cy="{F(hy + .4 * s)}" rx="{F(1 * s)}" ry="{F(1.1 * s)}" fill="#fff"/><ellipse cx="{F(x + 2.6 * s)}" '
        f'cy="{F(hy + .4 * s)}" rx="{F(1 * s)}" ry="{F(1.1 * s)}" fill="#fff"/><circle cx="{F(x - 2.4 * s)}" cy="{F(hy + .5 * s)}" r="{F(.75 * s)}" '
        f'fill="#3a2a1a"/><circle cx="{F(x + 2.8 * s)}" cy="{F(hy + .5 * s)}" r="{F(.75 * s)}" fill="#3a2a1a"/><path d="M{F(x - 3.6 * s)} '
        f'{F(hy - 1.6 * s)}q{F(1 * s)} {F(-.8 * s)} {F(2.2 * s)} 0M{F(x + 1.6 * s)} {F(hy - 1.6 * s)}q{F(1 * s)} {F(-.8 * s)} {F(2.2 * s)} 0" stroke="{hair}" '
          f'stroke-width="{F(.6 * s)}" fill="none"/><path d="M{F(x + .2 * s)} {F(hy + 1 * s)}q{F(1 * s)} {F(1.6 * s)} {F(-.4 * s)} {F(2 * s)}" '
          f'stroke="#000" stroke-width="{F(.5 * s)}" fill="none" opacity=".25"/><path d="M{F(x - 2 * s)} {F(hy + 4.4 * s)}q{F(2 * s)} {F(1.8 * s)} {F(4 * s)} 0" '
          f'stroke="#9a3a2a" stroke-width="{F(.7 * s)}" fill="#fff" /><ellipse cx="{F(x - 4.2 * s)}" cy="{F(hy + 2.8 * s)}" rx="{F(1.6 * s)}" ry="{F(1 * s)}" '
          f'fill="#e85a4a" opacity=".35"/><ellipse cx="{F(x + 4.2 * s)}" cy="{F(hy + 2.8 * s)}" rx="{F(1.6 * s)}" ry="{F(1 * s)}" fill="#e85a4a" opacity=".35"/>')
    # knitted bonnet: ribbed body, turned-up cuff, pompom
    o += (f'<path d="M{F(x - 7.6 * s)} {F(hy - 2 * s)}q{F(-.4 * s)} {F(-10 * s)} {F(7.6 * s)} {F(-10.5 * s)}q{F(8 * s)} {F(.5 * s)} {F(7.6 * s)} {F(10.5 * s)}z" fill="{knit}"/>'
          + "".join(f'<path d="M{F(x + (k - 3) * 2.2 * s)} {F(hy - 3 * s)}q{F(.2 * s)} {F(-4 * s)} {F((k - 3) * .5 * s)} {F(-8 * s)}" stroke="{knit_d}" stroke-width="{F(.5 * s)}" fill="none"/>' for k in range(7))
          + f'<path d="M{F(x - 8 * s)} {F(hy - 4.4 * s)}q{F(8 * s)} {F(-2 * s)} {F(16 * s)} 0v{F(3.4 * s)}q{F(-8 * s)} {F(-2 * s)} {F(-16 * s)} 0z" fill="{knit_d}"/><path d="M{F(x + 2 * s)} {F(hy - 12.5 * s)}m{F(-3.4 * s)} 0a{F(3.4 * s)} '
              f'{F(3.4 * s)} 0 1 0 {F(6.8 * s)} 0a{F(3.4 * s)} {F(3.4 * s)} 0 1 0 {F(-6.8 * s)} 0z" fill="#f4efe6"/><path '
              f'd="M{F(x + 2 * s)} {F(hy - 12.5 * s)}m{F(-3.4 * s)} 0a{F(3.4 * s)} {F(3.4 * s)} 0 1 0 {F(6.8 * s)} 0" fill="#000" opacity=".1"/>')
    if dark:
        o += f'<path d="{body}" fill="#141a40" opacity=".18"/>'
    return o


def donkey(x, base, dark):
    """The saint's donkey seen from the side, facing left: grey coat with a pale belly and muzzle,
    the dark cross on its shoulders, a leather halter with a bell, a red blanket and a wicker
    pannier heaped with gifts, mandarins and gingerbread. Its head nods and its ears twitch."""
    hide, pale, mane = ("#8e8882", "#e2dcd4", "#3e3630") if not dark else ("#5e5c68", "#9e9aa4", "#22202a")
    hide_d = blend(hide, "#000000", .28)
    X = lambda v: F(x + v)  # noqa: E731
    Y = lambda v: F(base + v)  # noqa: E731
    o = cast_shadow(x + 6, base, 110, 70, dark)
    # far legs (darker), tail
    def leg(lx, hind, c):
        if hind:
            d = (f"M{X(lx - 7)} {Y(-42)}h15c2 10 0 18-3 22l-3 14 1 3 1 3h-9l0-3 1-3-1-14c-1-6-3-14-2-22z")
        else:
            d = f"M{X(lx - 5)} {Y(-40)}h10l-1 22 0 12 1 3 1 3h-9l0-3 1-3 0-12z"
        return (f'<path d="{d}" fill="{c}"/><path d="M{X(lx - 4.5)} {Y(-5)}h9l1 5h-11z" fill="#2a2420"/><path d="M{X(lx - 4)} {Y(-6)}h8" '
            f'stroke="{pale}" stroke-width="1.6" opacity=".6"/><path d="M{X(lx - 3.5)} {Y(-19)}q3-2 6 0" stroke="#000" stroke-width=".8" fill="none" opacity=".25"/>')
    o += leg(-22, False, hide_d) + leg(44, True, hide_d)
    o += f'<path d="M{X(58)} {Y(-62)}q8 6 6 34" stroke="{hide}" stroke-width="3.4" fill="none" stroke-linecap="round"/><path d="M{X(63)} {Y(-30)}q4 6 0 14q-6-5-3-14z" fill="{mane}"/>'
    # body: withers, back, croup, rump, belly, chest; volume gradient, pale belly, dorsal stripe
    body = (f"M{X(-30)} {Y(-66)}C{X(-10)} {Y(-74)} {X(30)} {Y(-74)} {X(46)} {Y(-72)}C{X(62)} {Y(-70)} {X(66)} {Y(-54)} {X(58)} {Y(-42)}"
            f"C{X(54)} {Y(-36)} {X(50)} {Y(-32)} {X(42)} {Y(-30)}C{X(22)} {Y(-24)} {X(-10)} {Y(-24)} {X(-26)} {Y(-30)}C{X(-38)} {Y(-34)} {X(-42)} {Y(-42)} {X(-42)} {Y(-52)}C{X(-42)} {Y(-60)} {X(-36)} {Y(-64)} {X(-30)} {Y(-66)}Z")
    o += f'<path d="{body}" fill="{hide}"/><path d="{body}" fill="url(#donkv)"/>'
    o += f'<path d="M{X(-24)} {Y(-30)}C{X(-6)} {Y(-24)} {X(24)} {Y(-24)} {X(40)} {Y(-31)}C{X(24)} {Y(-34)} {X(-4)} {Y(-34)} {X(-24)} {Y(-30)}z" fill="{pale}" opacity=".5"/>'
    o += f'<path d="M{X(-28)} {Y(-68)}C{X(-8)} {Y(-75)} {X(30)} {Y(-75)} {X(56)} {Y(-68)}" stroke="{mane}" stroke-width="2" fill="none" opacity=".7"/>'
    o += f'<path d="M{X(-22)} {Y(-70)}q-4 12-8 24" stroke="{mane}" stroke-width="2.4" fill="none" opacity=".55" stroke-linecap="round"/>'
    o += f'<path d="M{X(40)} {Y(-68)}q18 4 16 26" stroke="#fff" stroke-width="2" fill="none" opacity=".18"/><path d="M{X(34)} {Y(-54)}q6 10 2 22" stroke="{hide_d}" stroke-width="1.2" fill="none" opacity=".6"/>'
    o += leg(-32, False, hide) + leg(34, True, hide)
    # blanket and pack saddle, then the pannier with its load
    o += f'<path d="M{X(-16)} {Y(-73)}C{X(4)} {Y(-77)} {X(24)} {Y(-77)} {X(38)} {Y(-73)}l2 30q-28 6-56 0z" fill="url(#blanket)"/>'
    o += f'<path d="M{X(-18)} {Y(-43)}q28 6 58 0" stroke="#e8c45a" stroke-width="2" fill="none"/>' + "".join(f'<path d="M{X(-17 + k * 3.4)} {Y(-43 + (k * 3.4 - 29) ** 2 / 840 * 6 - 6 + 6)}v4" stroke="#d8b04a" stroke-width="1"/>' for k in range(17))
    o += f'<path d="M{X(-16)} {Y(-70)}h52" stroke="#e8c45a" stroke-width="1" stroke-dasharray="3 2"/>'
    bx = x - 10
    o += f'<path d="M{F(bx)} {Y(-74)}h42l-3 30q-18 6-36 0z" fill="url(#wicker)"/>'
    o += "".join(f'<path d="M{F(bx + 1 + k * .45)} {Y(-70 + k * 4.4)}h{F(40 - k * .9)}" stroke="#6a4a1a" stroke-width="1.2" opacity=".7"/>' for k in range(6))
    o += "".join(f'<path d="M{F(bx + 4 + k * 6.6)} {Y(-74)}l{F(-.3 * (k - 2.7))} 32" stroke="#e2c088" stroke-width="1.1" opacity=".8"/>' for k in range(6))
    o += f'<path d="M{F(bx - 1)} {Y(-74)}h44" stroke="#5a3a12" stroke-width="3.2" stroke-linecap="round"/><path d="M{F(bx - 1)} {Y(-75)}h44" stroke="#c89a52" stroke-width="1"/>'
    o += (f'<rect x="{F(bx + 2)}" y="{Y(-92)}" width="15" height="18" fill="url(#giftg)"/><path d="M{F(bx + 9.5)} {Y(-92)}v18M{F(bx + 2)} '
        f'{Y(-84)}h15" stroke="#e8c45a" stroke-width="2.2"/><path d="M{F(bx + 9.5)} {Y(-92)}q-6-6-7 0q3 2 7 0q6-6 7 0q-3 2-7 0" '
          f'fill="#f2d27a"/><path d="M{F(bx + 2)} {Y(-92)}h3v18h-3z" fill="#000" opacity=".12"/><rect x="{F(bx + 21)}" y="{Y(-85)}" width="13" '
          f'height="11" fill="url(#giftb)"/><path d="M{F(bx + 27.5)} {Y(-85)}v11M{F(bx + 21)} {Y(-80)}h13" stroke="#f4f4f4" stroke-width="1.6"/>')
    o += mandarin(bx + 37, base - 79, 4.4) + mandarin(bx + 18, base - 77, 4) + mandarin(bx + 32, base - 88, 3.8)
    o += gingerbread_heart(bx + 9, base - 100, 1.1)
    # neck, head and ears nod together, from the withers
    head = (f'<path d="M{X(-28)} {Y(-68)}C{X(-36)} {Y(-78)} {X(-44)} {Y(-88)} {X(-50)} {Y(-95)}L{X(-60)} {Y(-86)}C{X(-56)} {Y(-74)} '
        f'{X(-50)} {Y(-60)} {X(-40)} {Y(-48)}z" fill="url(#donkn)"/><path d="M{X(-28)} {Y(-70)}' + "".join(f"l{F(-2.2 + (k % 2) * .4)} "
        f"{F(-3 - (k % 2) * 1.6)}l{F(-.6)} {F(2.2)}" for k in range(11)) + f'L{X(-28)} {Y(-66)}z" fill="{mane}"/><path d="M{X(-50)} '
        f'{Y(-96)}C{X(-56)} {Y(-99)} {X(-63)} {Y(-95)} {X(-67)} {Y(-89)}L{X(-81)} {Y(-73)}C{X(-85)} {Y(-67)} {X(-81)} {Y(-61)} {X(-75)} {Y(-62)}'
            f'C{X(-70)} {Y(-63)} {X(-66)} {Y(-66)} {X(-62)} {Y(-70)}C{X(-56)} {Y(-74)} {X(-51)} {Y(-79)} {X(-51)} {Y(-85)}C{X(-51)} '
            f'{Y(-91)} {X(-49)} {Y(-94)} {X(-50)} {Y(-96)}Z" fill="url(#donkh)"/><path d="M{X(-73)} {Y(-80)}L{X(-81)} {Y(-73)}C{X(-85)} '
            f'{Y(-67)} {X(-81)} {Y(-61)} {X(-75)} {Y(-62)}C{X(-70)} {Y(-63)} {X(-67)} {Y(-66)} {X(-65)} {Y(-70)}C{X(-66)} {Y(-75)} '
            f'{X(-69)} {Y(-79)} {X(-73)} {Y(-80)}z" fill="{pale}"/><path d="M{X(-80)} {Y(-70)}q2-2 3 1" stroke="#2a2420" stroke-width="1.2" '
            f'fill="none"/><path d="M{X(-79)} {Y(-64)}q3 1 6-1" stroke="#5a4a40" stroke-width=".8" fill="none"/><ellipse cx="{X(-61)}" cy="{Y(-87)}" rx="3.4" ry="3" fill="{pale}"/><ellipse cx="{X(-61)}" cy="{Y(-87)}" rx="2.1" ry="2" fill="#1a1410"/>'
            f'<circle cx="{X(-61.8)}" cy="{Y(-87.8)}" r=".7" fill="#fff"/><path d="M{X(-64)} {Y(-89.6)}q3-2 6 0" stroke="#1a1410" '
            f'stroke-width=".7" fill="none"/><path d="M{X(-56)} {Y(-76)}q4-8 4-16" stroke="#000" stroke-width="1" fill="none" opacity=".18"/>'
            # halter: noseband, cheek strap, brass rings, a bell on a red collar
            f'<path d="M{X(-76)} {Y(-77)}l10 9M{X(-69)} {Y(-82)}C{X(-62)} {Y(-82)} {X(-56)} {Y(-88)} {X(-52)} {Y(-96)}M{X(-62)} {Y(-71)}l6-8" stroke="#5a2a14" stroke-width="2.2" fill="none"/><circle cx="{X(-66)}" cy="{Y(-78)}" r="1.6" fill="none" '
            f'stroke="#d8b04a" stroke-width="1"/><path d="M{X(-42)} {Y(-52)}q-10-6-18-30" stroke="#a8242c" stroke-width="3" fill="none"/>'
            f'<path d="M{X(-49)} {Y(-63)}q-3 0-3 4h6q0-4-3-4z" fill="#e2b84a"/><circle cx="{X(-49)}" cy="{Y(-58.4)}" r=".9" fill="#7a5a1a"/>')
    ears = "".join(f'<g><path d="M{X(-52 + k * 6)} {Y(-95)}C{X(-58 + k * 6)} {Y(-108)} {X(-58 + k * 6)} {Y(-122)} {X(-53 + k * 6)} {Y(-130)}C{X(-48 + k * 6)} {Y(-122)} {X(-46 + k * 6)} {Y(-108)} '
        f'{X(-48 + k * 6)} {Y(-95)}z" fill="{hide_d if k else hide}"/><path d="M{X(-51.4 + k * 6)} {Y(-98)}C{X(-55 + k * 6)} {Y(-108)} {X(-55 + k * 6)} {Y(-118)} {X(-53 + k * 6)} {Y(-124)}C{X(-50 + k * 6)} '
        f'{Y(-116)} {X(-49 + k * 6)} {Y(-108)} {X(-50 + k * 6)} {Y(-98)}z" fill="{pale}" opacity=".8"/><path d="M{X(-56 + k * 6)} {Y(-124)}C{X(-55 + k * 6)} {Y(-127)} {X(-54 + k * 6)} {Y(-129)} '
        f'{X(-53 + k * 6)} {Y(-130)}C{X(-51 + k * 6)} {Y(-127)} {X(-50 + k * 6)} {Y(-125)} {X(-50 + k * 6)} {Y(-123)}z" fill="{mane}"/>{sway(x - 51 + k * 6, base - 96, 6, 3.4 + k * .7, k)}</g>' for k in (1, 0))
    o += motion(f'<g>{sway(x - 30, base - 62, 3.5, 4.2)}{head}{ears}</g>')
    return o


def fouettard(x, foot, dark):
    """Le Père Fouettard as told in Lorraine: a gruff man in a dark homespun robe and hood, a rope
    belt, a shaggy black beard and a bundle of birch switches; he stays a step behind the saint."""
    robe, robe_d, robe_l = ("#3a3230", "#241e1c", "#5a4e48") if not dark else ("#26222a", "#141218", "#3a3440")
    skin = "#d8a888"
    o = cast_shadow(x, foot, 40, 90, dark)
    o += f'<path d="M{x - 26} {foot}l8-118q10-10 20-10t18 10l8 118q-27 6-54 0z" fill="{robe}"/>'
    o += "".join(f'<path d="M{x - 18 + k * 9} {foot - 100}q{-2 + k * .6:.1f} 50 {-4 + k * 2:.0f} 98" stroke="{robe_d if k % 2 else robe_l}" stroke-width="1.4" fill="none" opacity=".7"/>' for k in range(5))
    o += f'<path d="M{x - 26} {foot}l8-118q4-4 8-6l-6 126q-5-1-10-2z" fill="{robe_d}" opacity=".6"/>'
    o += f'<path d="M{x - 20} {foot - 70}q20 6 40 0" stroke="#8a7a5a" stroke-width="2.4" fill="none"/><path d="M{x + 6} {foot - 68}q2 10-2 22M{x + 9} {foot - 68}q3 12 0 20" stroke="#8a7a5a" stroke-width="1.6" fill="none"/>'
    o += f'<path d="M{x - 18} {foot}q8-5 16 0zM{x + 4} {foot}q8-5 16 0z" fill="#1a1410"/>'
    # hood framing a stern, weathered face and a shaggy beard
    hy = foot - 132
    o += f'<path d="M{x - 18} {hy + 16}q-4-28 18-32q22 4 18 32q-6 4-8 0q2-18-10-20q-12 2-10 20q-2 4-8 0z" fill="{robe}"/><path d="M{x - 18} {hy + 16}q-4-28 18-32q-12 8-12 32z" fill="{robe_d}" opacity=".6"/>'
    o += f'<ellipse cx="{x}" cy="{hy + 2}" rx="9.5" ry="11" fill="{nightc(skin, dark, .2)}"/><path d="M{x - 9} {hy - 6}q9-5 18 0v5q-9-3-18 0z" fill="#000" opacity=".25"/>'
    o += f'<path d="M{x - 7} {hy - 2}l6 2M{x + 7} {hy - 2}l-6 2" stroke="#1a1410" stroke-width="2" stroke-linecap="round"/>'
    o += f'<circle cx="{x - 3.6}" cy="{hy + 1.4}" r="1.1" fill="#1a1410"/><circle cx="{x + 3.6}" cy="{hy + 1.4}" r="1.1" fill="#1a1410"/>'
    o += f'<path d="M{x} {hy + 1}q2.4 4 0 6" stroke="#a8705a" stroke-width="1.2" fill="none"/><path d="M{x - 6} {hy - 6}q2-1 4 0" stroke="#000" stroke-width=".6" opacity=".4"/>'
    beard = f"M{x - 10} {hy + 4}q-2 14 2 24l3-4 2 7 3-6 3 7 3-6 2 5 2-6q4-12 2-23q-3 6-10 7h-4q-7-1-10-7z"
    o += f'<path d="{beard}" fill="#1e1a18"/>' + "".join(f'<path d="M{x - 7 + k * 3.5} {hy + 10}q{(k % 3) - 1} 8 {k - 2:.0f} 16" stroke="#4a423c" stroke-width=".8" fill="none"/>' for k in range(5))
    o += f'<path d="M{x - 3} {hy + 8.6}h6" stroke="#7a3a2a" stroke-width="1"/>'
    # arms: a coiled whip at the belt, a bundle of switches over the shoulder
    o += f'<path d="M{x + 16} {foot - 110}q12 14 6 40l-8 2q2-20-6-30z" fill="{robe}"/><circle cx="{x + 18}" cy="{foot - 66}" r="4" fill="{nightc(skin, dark, .2)}"/>'
    o += f'<path d="M{x + 18} {foot - 64}q-2 18 6 30q6 10-4 18" stroke="#3a2a1a" stroke-width="1.6" fill="none"/><ellipse cx="{x + 12}" cy="{foot - 60}" rx="6" ry="4" fill="none" stroke="#3a2a1a" stroke-width="1.4"/>'
    o += f'<path d="M{x - 16} {foot - 110}q-10 16-6 34l8 2q-2-16 4-28z" fill="{robe}"/>'
    o += "".join(f'<path d="M{x - 12} {foot - 74}q{-6 + k * 1.4:.1f} -40 {-14 + k * 3:.0f} -66" stroke="{["#6a4a2a", "#7a5a3a", "#5a3a1e"][k % 3]}" stroke-width="1.1" fill="none"/>' for k in range(8))
    o += f'<path d="M{x - 16} {foot - 92}h8" stroke="#8a7a5a" stroke-width="3"/><circle cx="{x - 12}" cy="{foot - 76}" r="4" fill="{nightc(skin, dark, .2)}"/>'
    return o


def nicholas(x, foot, dark):
    """Saint Nicholas, bishop of Myra: a white alb with a lace hem, a red chasuble whose gold
    Y-orphrey is embroidered and jewelled, white gloves with the episcopal ring, a pectoral cross,
    a mitre embroidered in gold with its lappets, a long white beard and a gilded crozier. His
    right hand blesses and waves; light falls from the left."""
    red_d, gold_d, alb = "#6a0e14", "#8a6418", "#f4f1ea"
    o = cast_shadow(x + 6, foot, 70, 120, dark)
    # alb with lace hem, shoes
    o += f'<path d="M{x - 30} {foot}l7-112h46l7 112q-30 6-60 0z" fill="url(#albg)"/>'
    o += "".join(f'<path d="M{x - 20 + k * 8} {foot - 90}q{-1 + k * .5:.1f} 44 {-3 + k:.0f} 88" stroke="#c8c0b4" stroke-width="1" fill="none"/>' for k in range(6))
    o += f'<path d="M{x - 30} {foot - 12}q30 5 60 0v10q-30 6-60 0z" fill="#fbfaf6"/>' + "".join(
        f'<circle cx="{x - 27 + k * 6}" cy="{foot - 7 + abs(k - 4.5) * .2:.1f}" r="1.5" fill="none" stroke="#c8c0b4" stroke-width=".7"/>' for k in range(10))
    o += f'<path d="M{x - 30} {foot - 2}' + "".join("q1.5 3 3 0" for _ in range(20)) + '" stroke="#c8c0b4" stroke-width=".8" fill="none"/>'
    o += f'<path d="M{x - 20} {foot}q7-7 16 0zM{x + 4} {foot}q7-7 16 0z" fill="{red_d}"/>'
    # lappets of the mitre, behind the shoulders
    o += f'<path d="M{x - 10} {foot - 168}l-5 30h7l2-28zM{x + 10} {foot - 168}l5 30h-7l-2-28z" fill="#a01a22"/>' + "".join(
        f'<path d="M{x + sx} {foot - 138}v3" stroke="#f2d27a" stroke-width=".8"/>' for sx in (-15, -13, -11, -9, 9, 11, 13, 15))
    # chasuble: bell-shaped, velvet volume, deep folds, gold hem and embroidered Y-orphrey
    cape = f"M{x} {foot - 156}c-28 0-44 10-48 32l-12 100q60 16 120 0l-12-100c-4-22-20-32-48-32z"
    o += f'<path d="{cape}" fill="url(#copev)"/><path d="{cape}" fill="url(#copeh)"/>'
    for k, (fx, c, w) in enumerate([(-34, red_d, 3), (-22, "#d84048", 2), (24, red_d, 3), (36, "#d84048", 1.6), (-8, red_d, 1.6)]):
        o += f'<path d="M{x + fx * .6} {foot - 132}q{fx * .3:.1f} 50 {fx * .55:.1f} 106" stroke="{c}" stroke-width="{w}" fill="none" opacity="{.5 if k % 2 else .55}"/>'
    o += f'<path d="M{x - 60} {foot - 24}q60 16 120 0v-7q-60 16-120 0z" fill="url(#goldh)"/>'
    o += "".join(f'<path d="M{x - 56 + k * 7} {foot - 25 + (abs(k - 8) * .45):.1f}l1.6-2.4 1.6 2.4-1.6 2.4z" fill="#b0202a"/>' for k in range(17))
    o += f'<path d="M{x - 8} {foot - 108}h16v86h-16z" fill="url(#goldh)"/>'
    o += "".join(f'<g transform="translate({x} {foot - 98 + k * 13})"><path d="M0-5l5 5-5 5-5-5z" fill="#a01a22"/><circle r="1.6" fill="{["#3a6ac8", "#2a8a4a"][k % 2]}"/>'
                 f'<circle cx="-.5" cy="-.5" r=".5" fill="#fff"/></g>' for k in range(6))
    o += f'<path d="M{x - 8} {foot - 108}v86M{x + 8} {foot - 108}v86" stroke="{gold_d}" stroke-width="1"/>'
    o += "".join(f'<path d="M{x + k * 30} {foot - 144}q{-k * 4} 18 {-k * 22} 36l{k * 8} 0q{k * 14} -12 {k * 22} -34z" fill="url(#goldh)"/>'
        f'<path d="M{x + k * 30} {foot - 144}q{-k * 4} 18 {-k * 22} 36" stroke="{gold_d}" stroke-width=".8" fill="none"/>' for k in (-1, 1))
    # left arm holding the crozier, viewer's right: chasuble over the forearm, alb cuff, gloved fist
    cz = x + 48
    o += f'<path d="M{x + 32} {foot - 146}q22 10 22 50l-14 6q-2-26-14-38z" fill="url(#copev)"/><path d="M{x + 40} {foot - 92}l14-6" stroke="url(#goldh)" stroke-width="4"/>'
    o += f'<path d="M{x + 40} {foot - 96}l12-5 2 8-12 5z" fill="{alb}"/>'
    o += f'<rect x="{cz - 2.2}" y="{foot - 200}" width="4.4" height="200" fill="url(#goldv)"/><path d="M{cz + 1.4} {foot - 200}v200" stroke="{gold_d}" stroke-width=".6"/>'
    for ky, rx in ((foot - 182, 5), (foot - 64, 3.6), (foot - 140, 3)):
        o += f'<ellipse cx="{cz}" cy="{ky}" rx="{rx}" ry="{rx * .8:.1f}" fill="url(#goldh)"/><path d="M{cz - rx} {ky}h{2 * rx}" stroke="{gold_d}" stroke-width=".6"/>'
    o += (f'<path d="M{cz} {foot - 200}c0-14 8-24 20-24c13 0 18 10 18 18c0 12-10 16-17 16c-8 0-12-5-12-11c0-5 4-8 8-8" stroke="{gold_d}" stroke-width="5.4" fill="none" stroke-linecap="round"/><path d="M{cz - .7} '
        f'{foot - 200}c0-14 8-23.4 20.7-23.4c12 0 17.3 9.4 17.3 17.4c0 11-9 15.4-16.4 15.4c-7 0-11.6-4.4-11.6-10.4c0-4.4 3.4-7.4 7.4-7.4" stroke="url(#goldd)" stroke-width="3" fill="none" stroke-linecap="round"/>'
          + "".join(f'<path d="M{F(cz + 20 + 19 * math.cos(a))} {F(foot - 206 + 19 * math.sin(a))}l{F(4 * math.cos(a - .5))} '
              f'{F(4 * math.sin(a - .5))}" stroke="{gold_d}" stroke-width="2.2" stroke-linecap="round"/>' for a in (-2.9, -2.2, -1.5, -.8, -.1, .6))
          + f'<path d="M{cz + 4} {foot - 214}q4-6 10-8" stroke="#fff8d8" stroke-width="1" fill="none" opacity=".8"/>')
    o += f'<path d="M{cz - 5} {foot - 104}h10v12h-10z" fill="#f4f2ec"/><path d="M{cz - 5} {foot - 101}h10M{cz - 5} {foot - 97}h10" stroke="#cfc8bc" stroke-width=".7"/>'
    # head: white hair, face with brow and lids, ears, rosy cheeks, nose
    hy = foot - 168
    o += f'<path d="M{x - 14} {hy - 6}q-4 14 1 22h26q5-8 1-22z" fill="#e8e6e2"/>' + "".join(f'<path d="M{x + sx} {hy - 4}q{sx * .1:.1f} 10 {sx * .1:.1f} 18" stroke="#c8c4bc" stroke-width=".7" fill="none"/>' for sx in (-12, -10, 10, 12))
    o += f'<ellipse cx="{x - 12.5}" cy="{hy + 1}" rx="2.4" ry="3.6" fill="url(#nskin)"/><ellipse cx="{x + 12.5}" cy="{hy + 1}" rx="2.4" ry="3.6" fill="url(#nskin)"/>'
    o += f'<ellipse cx="{x}" cy="{hy}" rx="12" ry="14" fill="url(#nskin)"/>'
    o += f'<path d="M{x - 9} {hy - 9}q3-1.4 6 0M{x - 7} {hy - 11}q5-1 9 1" stroke="#b07a5e" stroke-width=".5" fill="none" opacity=".6"/>'
    for ex in (-4.6, 4.6):
        o += (f'<path d="M{x + ex - 2.6} {hy - .6}q2.6-2.2 5.2 0q-2.6 1.6-5.2 0z" fill="#fff"/><circle cx="{x + ex + .3}" cy="{hy - .6}" r="1.2" '
            f'fill="#5a7a9a"/><circle cx="{x + ex + .3}" cy="{hy - .6}" r=".55" fill="#1a1410"/><circle cx="{x + ex}" cy="{hy - 1.1}" r=".35" fill="#fff"/><path '
              f'd="M{x + ex - 2.8} {hy - .8}q2.8-2.8 5.6 0" stroke="#7a4a3a" stroke-width=".7" fill="none"/><path d="M{x + ex + (2.8 if ex > 0 else -2.8)} '
              f'{hy}l{1.6 if ex > 0 else -1.6} .8M{x + ex + (2.8 if ex > 0 else -2.8)} {hy - .8}l{1.8 if ex > 0 else -1.8} -.2" stroke="#b07a5e" stroke-width=".4" opacity=".7"/>')
    o += (f'<path d="M{x - 9} {hy - 4.6}q2-3 7-1.4M{x + 9} {hy - 4.6}q-2-3-7-1.4" stroke="#fff" stroke-width="2.6" stroke-linecap="round" '
          f'fill="none"/><path d="M{x - 9} {hy - 4}l-2 1M{x + 9} {hy - 4}l2 1" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/>')
    o += f'<ellipse cx="{x - 7}" cy="{hy + 4}" rx="3.2" ry="2" fill="#e0705a" opacity=".38"/><ellipse cx="{x + 7}" cy="{hy + 4}" rx="3.2" ry="2" fill="#e0705a" opacity=".38"/>'
    o += f'<path d="M{x - 1} {hy - 2}q-1 5-2.4 7q2 1.6 4.8 0" stroke="#b07a5e" stroke-width="1" fill="none"/><path d="M{x + 1.4} {hy + 3.6}q1 1 2.2 .4" stroke="#8a5a4a" stroke-width=".6" fill="none"/>'
    # beard: layered locks, shaded underneath; moustache; lower lip
    beard = f"M{x - 13} {hy + 2}q-3 18 2 34q5 16 11 24l3-7 3 8q6-9 11-25q5-16 2-34q-4 9-13 10h-6q-9-1-13-10z"
    o += f'<path d="{beard}" fill="url(#beardg)"/>'
    o += "".join(f'<path d="M{x - 11 + k * 3.2} {hy + 9}q{(k % 3 - 1) * 2} 16 {(k - 3.5) * 1.6:.1f} {34 + (3.5 - abs(k - 3.5)) * 3:.0f}" '
        f'stroke="{["#d6d2ca", "#fff", "#bdb8b0"][k % 3]}" stroke-width="{.9 if k % 3 else .7}" fill="none"/>' for k in range(8))
    o += f'<path d="M{x - 1} {hy + 4}q-3 4-1 10M{x + 2} {hy + 4}q4 5 1 12" stroke="#c4c0b8" stroke-width=".7" fill="none"/>'
    o += f'<path d="M{x - 2.6} {hy + 9.4}q2.6 2 5.2 0q-1 2.4-2.6 2.4t-2.6-2.4z" fill="#b06a5a"/>'
    o += f'<path d="M{x} {hy + 6}q-5-2.6-10 1.4q-4 2.4-7 .6q3 6 10 3q4-1.6 7-2.4zM{x} {hy + 6}q5-2.6 10 1.4q4 2.4 7 .6q-3 6-10 3q-4-1.6-7-2.4z" fill="#fbfaf8"/>'
    o += f'<path d="M{x - 3} {hy + 6.6}q-5 0-9 3M{x + 3} {hy + 6.6}q5 0 9 3" stroke="#cfcac2" stroke-width=".5" fill="none"/>'
    # pectoral cross on its chain, over the beard
    o += f'<path d="M{x - 12} {foot - 140}q12 26 12 30q0-4 12-30" stroke="url(#goldh)" stroke-width="1" fill="none"/>'
    o += f'<path d="M{x - 1.6} {foot - 110}h3.2v4.4h4.4v3.2h-4.4v9h-3.2v-9h-4.4v-3.2h4.4z" fill="url(#goldd)" stroke="{gold_d}" stroke-width=".4"/><circle cx="{x}" cy="{foot - 104}" r="1.4" fill="#b0202a"/>'
    # mitre: silk with a sheen, white lining at the slit, gold bands with pearls and gems, a cross
    my = hy - 11
    mit = f"M{x - 14} {my}v-24q6-13 14-24q8 11 14 24v24z"
    o += f'<path d="{mit}" fill="url(#mitreg)"/><path d="M{x - 14} {my}v-24q6-13 14-24v48z" fill="#000" opacity=".1"/>'
    o += f'<path d="M{x - 13} {my - 24}q6-12 13-22q7 10 13 22" stroke="#f4f1ea" stroke-width="1.2" fill="none"/>'
    o += f'<path d="M{mit[1:]}" stroke="url(#goldd)" stroke-width="2" fill="none"/>'
    o += f'<rect x="{x - 14.5}" y="{my - 7}" width="29" height="7" fill="url(#goldh)"/>' + "".join(f'<circle cx="{x - 12 + k * 3}" cy="{my - 7}" r=".8" fill="#fbf6ea"/>' for k in range(9))
    o += "".join(f'<circle cx="{x + gx}" cy="{my - 3.5}" r="1.6" fill="{c}"/><circle cx="{x + gx - .5}" cy="{my - 4}" r=".5" fill="#fff"/>' for gx, c in ((-9, "#2a8a4a"), (-3, "#b0202a"), (3, "#3a6ac8"), (9, "#2a8a4a")))
    o += f'<path d="M{x - 3.4} {my - 7}v-30q3.4-7 6.8 0v30z" fill="url(#goldh)"/>' + "".join(f'<circle cx="{x}" cy="{my - 12 - k * 5}" r=".8" fill="#fbf6ea"/>' for k in range(4))
    o += f'<path d="M{x} {my - 42}v-9M{x - 4} {my - 47}h8" stroke="url(#goldd)" stroke-width="2"/><circle cx="{x}" cy="{my - 47}" r="1.2" fill="#b0202a"/>'
    o += f'<path d="M{x - 7} {my - 30}q3-6 6-12" stroke="#fff" stroke-width="1.6" fill="none" opacity=".22" stroke-linecap="round"/>'
    if dark:
        o += f'<path d="{cape}" fill="#141a40" opacity=".2"/><path d="M{x - 30} {foot}l7-112h46l7 112q-30 6-60 0z" fill="#141a40" opacity=".22"/>'
    # right hand raised in blessing: chasuble over the upper arm, alb sleeve, glove, ring — it waves
    arm = (f'<path d="M{x - 32} {foot - 146}q-24 8-28 44l14 6q4-20 14-30z" fill="url(#copev)"/>'
           f'<path d="M{x - 60} {foot - 102}l14 6" stroke="url(#goldh)" stroke-width="4"/><path d="M{x - 60} {foot - 104}l-2 -8 12 4 2 '
           f'8z" fill="{alb}"/><path d="M{x - 57} {foot - 112}q-6-6-4-18l2.6-.2q.4 6 2.4 9l-.4-15 2.8-.4 1.2 14.6 1-13.4 2.8.2-.6 14 2.4-4q2 0 1.6 '
           f'2l-2.6 6q-2 6-9 5z" fill="#f6f4ee"/><path d="M{x - 51} {foot - 124}v6M{x - 48} {foot - 124}v6" stroke="#cfc8bc" stroke-width=".5"/>'
           f'<path d="M{x - 53} {foot - 116}h4" stroke="url(#goldh)" stroke-width="2"/><circle cx="{x - 51}" cy="{foot - 116}" r="1.3" fill="#6a2a8a"/>')
    o += motion(f'<g>{sway(x - 32, foot - 146, 5, 3.2)}{arm}</g>')
    return o


def nicholas_firework(i, x, y, rr, n, c, dl, dark):
    """A burst of dotted trails that open, droop under gravity and fade; no round flash."""
    trails, tips = [], []
    for j in range(n):
        a = j * 2 * math.pi / n + i * .4
        ex, ey = math.cos(a) * rr, math.sin(a) * rr
        trails.append(f"M{F(ex * .12)} {F(ey * .12)}Q{F(ex * .7)} {F(ey * .7 - rr * .04)} {F(ex)} {F(ey + rr * .3)}")
        tips.append(f"M{F(ex)} {F(ey + rr * .3)}h.1")
    burst = (f'<path d="{"".join(trails)}" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-dasharray=".1 3" fill="none"/>'
             f'<path d="{"".join(trails)}" stroke="{c}" stroke-width=".5" fill="none" opacity=".45"/>'
             f'<path d="{"".join(tips)}" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>')
    return motion(f'<g transform="translate({x} {y})"><path d="M0 {300 - y}V0" stroke="{c}" stroke-width="1.4" stroke-dasharray="1 5" opacity="0">'
                  f'<animate attributeName="opacity" values="0;.8;0;0" keyTimes="0;.15;.25;1" dur="3.6s" begin="-{dl}s" repeatCount="indefinite"/></path>'
                  f'<g opacity="{0 if SC.LAYER == "motion" else 1}"><animateTransform attributeName="transform" type="scale" values=".1;.1;1;1.08" keyTimes="0;.25;.5;1" dur="3.6s" '
                  f'begin="-{dl}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0;1;0" keyTimes="0;.25;.4;1" dur="3.6s" begin="-{dl}s" repeatCount="indefinite"/>{burst}</g></g>')


def saint_nicholas(dark):
    defs = lin("sky", [(0, "#b8cce4"), (.55, "#dfe7f1"), (.85, "#f3e2cf"), (1, "#f6d8bc")] if not dark else [(0, "#060c26"), (.6, "#162048"), (1, "#30285a")])
    sh = "#6a7ea8" if not dark else "#04061a"
    defs += f'<linearGradient id="snshadow" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{sh}" stop-opacity=".55"/><stop offset="1" stop-color="{sh}" stop-opacity="0"/></linearGradient>'
    defs += lin("snowg", [(0, "#f8fafd"), (.5, "#eef2f8"), (1, "#dfe6f1")] if not dark else [(0, "#cfd8ea"), (.5, "#b8c4dc"), (1, "#9aa8c6")])
    st = ("#a89a86", "#d8ccb8", "#c4b6a2", "#9a8c78") if not dark else ("#22263e", "#3a3e5e", "#2c3050", "#1c2036")
    defs += lin("stonev", [(0, st[0]), (.15, st[1]), (.6, st[2]), (1, st[3])], 1, 0)
    defs += '<linearGradient id="domeh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset=".4" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>'
    defs += lin("goldh", GOLD, 1, 0) + lin("goldv", GOLD, 1, 0) + lin("goldd", GOLD, 1, 1)
    defs += lin("copev", [(0, "#d23a40"), (.4, "#b01e28"), (1, "#7a1018")])
    defs += ('<linearGradient id="copeh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".28"/><stop offset=".25" stop-color="#fff" '
        'stop-opacity=".1"/><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".38"/></linearGradient>')
    defs += lin("albg", [(0, "#d8d2c8"), (.25, "#fbfaf6"), (.7, "#ece8e0"), (1, "#c8c0b4")], 1, 0)
    defs += lin("mitreg", [(0, "#8a121a"), (.3, "#d23a40"), (.55, "#b01e28"), (1, "#6a0e14")], 1, 0)
    defs += lin("nskin", [(0, "#f6d2b6"), (.6, "#eab896"), (1, "#c88e70")], 1, 1)
    defs += lin("beardg", [(0, "#ffffff"), (.6, "#f0eee8"), (1, "#c8c4bc")], .3, 1)
    for k, c in enumerate(SKINS):
        defs += lin(f"kskin{k}", [(0, blend(c, "#ffffff", .15)), (1, blend(c, "#000000", .15))], 1, 1)
    hide = "#8e8882" if not dark else "#5e5c68"
    defs += lin("donkv", [(0, blend(hide, "#ffffff", .12)), (.5, hide), (1, blend(hide, "#000000", .25))])
    defs += lin("donkn", [(0, blend(hide, "#ffffff", .1)), (1, blend(hide, "#000000", .2))], 1, 0)
    defs += lin("donkh", [(0, blend(hide, "#ffffff", .15)), (1, blend(hide, "#000000", .15))], 1, 1)
    defs += lin("blanket", [(0, "#c42a32"), (1, "#7a1218")])
    defs += lin("wicker", [(0, "#c89a52"), (.5, "#b0823e"), (1, "#7a5622")])
    defs += lin("giftg", [(0, "#3a9a5a"), (1, "#1e5a32")], 1, 1) + lin("giftb", [(0, "#4a7ae0"), (1, "#22449a")], 1, 1)
    defs += SC.rad("mand", [(0, "#ffb050", 1), (.7, "#f2840e", 1), (1, "#c85a08", 1)])
    defs += lin("lanon", [(0, "#fff0b0"), (.5, "#ffb84a"), (1, "#e0702a")], 1, 0) + lin("lanoff", [(0, "#ffd08a"), (1, "#e88a3a")], 1, 0)
    o = sky() + FLAMES
    if dark:
        o += stars(90, 61, "#fff", 210)
        o += '<path d="M600 86a18 18 0 1 0 16 26a14 14 0 1 1-16-26z" fill="#f4f0dc" opacity=".95"/><path d="M604 96a2 2 0 1 0 1 0" fill="#000" opacity=".06"/>'
        for i, (fx, fy, rr, n, c, dl) in enumerate(((470, 120, 40, 24, "#ffd86a", 0), (690, 150, 28, 20, "#ffffff", 1.2), (250, 130, 34, 20, "#ff8a5a", 2.2), (660, 96, 24, 18, "#8ac0ff", 1.8))):
            o += nicholas_firework(i, fx, fy, rr, n, c, dl, dark)
    else:
        o += cloud(200, 90, .9, "#ffffff", .9, 20, 90) + cloud(520, 64, .7, "#ffffff", .85, -14, 80)
    o += ridge(232, 14, 8, 63, "#aebdd4" if not dark else "#18224a", op=.9)
    o += ridge(250, 8, 10, 65, "#c6d2e2" if not dark else "#1c2850", op=.9)
    o += haze(240, 280, "#e4ebf3" if not dark else "#18224a", .55)
    parts = {}
    for k in range(34):
        x = -350 + k * 24 + (k * 13) % 11
        conifer(x, 280, 22 + (k * 7) % 14, "#5e7e98" if not dark else "#14223e", "#f4f7fb" if not dark else "#c8d2e6", random.Random(k + 60), parts)
    o += "".join(f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in parts.items())
    o += basilica(512, 318, dark)
    walls = ["#c8b49a", "#d6c6a8", "#b8a48c", "#cdbfae", "#bca890"] if not dark else ["#2a2440", "#1c2848", "#262a44", "#202a46", "#2a2642"]
    roofs = ["#8a4a3a", "#6a5a50"] if not dark else ["#140f20", "#0e1428"]
    for k in range(17):
        x = -340 + k * 50
        if 430 < x < 590:
            continue
        o += town_house(x, 318, 42, 38 + (k * 17) % 24, walls[k % 5], roofs[k % 2], "#f6f9fc" if not dark else "#d4dcec", dark, k + 30)
    o += haze(286, 322, "#e8eef5" if not dark else "#1c2850", .35)
    o += ridge(314, 4, 14, 64, "#f4f7fb" if not dark else "#c9d3e6")
    for x in (-200, -40, 140, 300, 420):
        o += street_lamp(x, 340, dark)
    o += f'<path d="M-360 340Q100 326 760 346V480H-360z" fill="url(#snowg)"/><path d="M-360 340Q100 326 760 346v6Q100 332-360 346z" fill="{big("#f6f8fc" if not dark else "#d4dcec")}"/>'
    # drifts with a lit crest and a blue hollow, a trodden path, hoof and boot prints, glints
    for dx, dy, w in ((-300, 400, 160), (-60, 446, 200), (180, 392, 150)):
        o += (f'<path d="M{dx} {dy}q{w * .3} -16 {w * .6} -10q{w * .3} 6 {w * .4} 10z" fill="{"#fbfcfe" if not dark else "#dce4f2"}"/><path '
              f'd="M{dx + w * .6:.0f} {dy - 10}q{w * .3:.0f} 6 {w * .4:.0f} 10" stroke="{"#c4d0e4" if not dark else "#8a98b8"}" stroke-width="2" fill="none"/>')
    o += f'<path d="M-360 420Q120 396 470 446L760 470V480H-360z" fill="{"#e8eef6" if not dark else "#aeb9d2"}" opacity=".7"/>'
    o += "".join(f'<path d="M{F(60 + k * 30)} {F(432 + k * 1.6)}q2-3 4 0q-2 2-4 0z" fill="{"#b0bcd4" if not dark else "#7a88a8"}"/>' for k in range(13))
    o += "".join(f'<path d="M{F(x)} {F(y)}h.1" stroke="#fff" stroke-width="1.4" stroke-linecap="round" opacity=".9"/>'
                 for x, y in [(random.Random(k).uniform(-340, 700), random.Random(k + 99).uniform(350, 478)) for k in range(60)])
    # children, the donkey, Père Fouettard a step behind, then Saint Nicholas
    o += kid(334, 466, 60, "#2f6a9a", "#26324a", "#c83a3a", SKINS[3], HAIRS[0], "up",
             lambda hx, hy, s: gingerbread_heart(hx + 1, hy - 9 * s, 1.15 * s), dark)
    o += kid(378, 470, 74, "#5a8a3a", "#3a3a4a", "#d8607a", SKINS[0], HAIRS[4], "up",
             lambda hx, hy, s: paper_lantern(hx, hy, s, dark, 0), dark, girl=True)
    o += kid(418, 466, 66, "#d0702a", "#2a2a3a", "#2f5fc8", SKINS[1], HAIRS[2], "out",
             lambda hx, hy, s: f'<path d="M{F(hx)} {F(hy)}l{F(11 * s)} {F(-6 * s)}" stroke="#e8701a" stroke-width="{F(3.2 * s)}" '
                 f'stroke-linecap="round"/><path d="M{F(hx + 2 * s)} {F(hy - 1.6 * s)}l{F(2 * s)} {F(1.6 * s)}M{F(hx + 6 * s)} {F(hy - 3.6 * s)}l{F(1.4 * s)} '
                 f'{F(1.4 * s)}" stroke="#b04a0a" stroke-width="{F(.5 * s)}"/><path d="M{F(hx)} {F(hy)}l{F(-3 * s)} {F(-4 * s)}M{F(hx)} '
                 f'{F(hy)}l{F(-4.6 * s)} {F(-1 * s)}M{F(hx)} {F(hy)}l{F(-2 * s)} {F(-5 * s)}" stroke="#3a8a3a" stroke-width="{F(1.2 * s)}"/>', dark)
    o += donkey(520, 458, dark)
    o += fouettard(690, 444, dark)
    o += nicholas(610, 454, dark)
    r = random.Random(66)
    flake = '<circle r="1.6" fill="#fff"/>'
    small = '<circle r="1" fill="#fff" opacity=".8"/>'
    o += "".join(falling(flake if k % 3 else small, r.uniform(-50, 720), r.uniform(-40, 40), r.uniform(10, 18), r.uniform(0, 16), False) for k in range(54))
    return svg(o, defs)


# --------------------------------------------------------------------------------------- common
def common_defs(dark, shadow="#5a6a8a"):
    """Gradients shared by the figures: skins, gold, the cast shadow (`shadow` is its color)."""
    d = (f'<linearGradient id="snshadow" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{shadow}" stop-opacity=".55"/>'
         f'<stop offset="1" stop-color="{shadow}" stop-opacity="0"/></linearGradient>')
    for k, c in enumerate(SKINS):
        c = nightc(c, dark, .18)
        d += lin(f"fskin{k}", [(0, blend(c, "#ffffff", .14)), (.6, c), (1, blend(c, "#000000", .18))], 1, 1)
    d += lin("goldh", GOLD, 1, 0) + lin("goldd", GOLD, 1, 1)
    d += lin("glass", [(0, "#ffffff"), (1, "#c8d8e8")], 1, 1) + FE.litgrad()
    return d


def shadow(x, foot, w, ln, dark, op=None):
    """A long soft shadow cast to the right, tapering with distance."""
    o = op if op is not None else (.4 if dark else .55)
    return (f'<path d="M{F(x - w / 2)} {F(foot)}Q{F(x)} {F(foot - 2)} {F(x + w / 2)} {F(foot)}L{F(x + w / 2 + ln)} {F(foot + 4)}'
            f'Q{F(x + ln * .5)} {F(foot + 8)} {F(x - w / 2)} {F(foot + 2)}z" fill="url(#snshadow)" opacity="{o}"/>')


ARMS = {  # hand position per pose, in units of h/100 from the shoulder side, (dx outward, y)
    "down": (2.5, -45), "up": (4, -114), "out": (16, -74), "wave": (9, -100), "front": (-6, -56),
    "chest": (-9, -66), "hip": (4, -55), "raise": (12, -92), "forward": (10, -62),
}


def figure(x, foot, h, top, bottom, skin, hair, *, kind="adult", dress=None, coat=None, pose=("down", "down"),
           hold=None, hold_back=None, hat=None, hair_style="short", beard=None, apron=None, shoes="#2a2220",
           dark=False, scarf=None, smile=True, cast=True, eyes="front", collar=None, belt=None, sleeves=None):
    """A person seen from the front, lit from the left. `kind` adult or child sets the proportions
    (a head of 1/7 or 1/5 of the height). `dress` is a skirt length (a y in units, e.g. -18),
    `coat` a coat hem. `pose` the (right, left) arms from ARMS or (dx, y) tuples. `hold(hr, hl, u)`
    draws what the hands hold, in front; `hold_back` behind the body. `hat`: cap, beret, bonnet,
    tyrolean, crown, candles, cone, chef, wreath, straw, party, flatcap."""
    u = h / 100
    child = kind == "child"
    P = lambda dx, dy: (x + dx * u, foot + dy * u)  # noqa: E731
    top, bottom = nightc(top, dark), nightc(bottom, dark)
    top_d, top_l = blend(top, "#000000", .3), blend(top, "#ffffff", .18)
    bot_d = blend(bottom, "#000000", .3)
    sk = SKINS.index(skin) if skin in SKINS else 0
    skin_c = nightc(skin, dark, .18)
    hair = nightc(hair, dark, .15)
    head_y, hrx, hry = (-85, 8.4, 9.8) if child else (-92, 5.6, 7)
    sh_y, sh_w = (-72, 11) if child else (-80, 11.5)
    hip_y, crotch = (-44, -40) if child else (-48, -45)
    o = []
    if cast:
        o.append(shadow(x, foot, 20 * u, 46 * u, dark))
    if hold_back:
        o.append(hold_back(P(*_hand("right", pose[0], child)), P(*_hand("left", pose[1], child)), u))
    # long hair behind the shoulders
    if hair_style in ("long", "braids"):
        o.append(f'<path d="M{F(x - hrx * 1.1 * u)} {F(foot + (head_y - 2) * u)}q{F(-2 * u)} {F(14 * u)} {F(1 * u)} {F(22 * u)}h{F(hrx * 2 * u)}q{F(3 * u)} {F(-8 * u)} {F(1 * u)} {F(-22 * u)}z" fill="{hair}"/>')
    # legs, shoes
    leg_w = 6.2 if not child else 5.6
    for side in (-1, 1):
        lx = x + side * 4 * u
        c = bottom if side < 0 else bot_d
        o.append(f'<path d="M{F(lx - leg_w / 2 * u - side * .4 * u)} {F(foot + hip_y * u)}h{F(leg_w * u)}l{F(-.8 * u)} {F((-hip_y - 3) * u)}h{F(-(leg_w - 1.6) * u)}z" fill="{c}" stroke="{blend(bottom, "#000000", .4)}" '
            f'stroke-width="{F(.5 * u)}"/><path d="M{F(lx - side * .4 * u)} {F(foot + (hip_y * .45) * u)}q{F(1 * u)} {F(.8 * u)} {F(2 * u)} 0" stroke="#000" stroke-width="{F(.4 * u)}" fill="none" opacity=".2"/>')
        o.append(f'<path d="M{F(lx - 3 * u)} {F(foot - 3.2 * u)}h{F(6 * u)}q{F(3 * u)} 0 {F(3 * u)} {F(3.2 * u)}h{F(-9 * u)}z" '
            f'fill="{shoes}"/><path d="M{F(lx - 2 * u)} {F(foot - 2.6 * u)}h{F(3 * u)}" stroke="#fff" stroke-width="{F(.5 * u)}" opacity=".25"/>')
    o.append(f'<path d="M{F(x - .4 * u)} {F(foot + crotch * u)}v{F(-crotch * u - 4 * u)}" stroke="#000" stroke-width="{F(.5 * u)}" opacity=".2"/>')
    # skirt / dress / coat below the waist
    hem = dress if dress is not None else coat
    if hem is not None:
        o.append(f'<path d="M{F(x - 9 * u)} {F(foot + (hip_y - 6) * u)}h{F(18 * u)}l{F(5 * u)} {F((hem - hip_y + 6) * u)}q{F(-14 * u)} {F(3 * u)} {F(-28 * u)} 0z" fill="{top if dress is None or dress is True else top}"/>'
            f'<path d="M{F(x + 3 * u)} {F(foot + (hip_y - 6) * u)}h{F(6 * u)}l{F(5 * u)} {F((hem - hip_y + 6) * u)}q{F(-5 * u)} {F(1.4 * u)} {F(-9 * u)} {F(1.4 * u)}z" fill="#000" opacity=".16"/>'
                 + "".join(f'<path d="M{F(x + k * 4 * u)} {F(foot + (hip_y - 2) * u)}l{F(k * 1.6 * u)} {F((hem - hip_y) * u)}" stroke="{top_d}" stroke-width="{F(.5 * u)}" opacity=".6"/>' for k in (-2, -1, 1, 2)))
    if apron:
        o.append(f'<path d="M{F(x - 7 * u)} {F(foot + (hip_y - 8) * u)}h{F(14 * u)}l{F(2 * u)} {F(((hem or hip_y + 20) - hip_y + 4) * u)}h{F(-18 * u)}z" '
            f'fill="{nightc(apron, dark)}"/><path d="M{F(x - 7 * u)} {F(foot + (hip_y - 8) * u)}h{F(14 * u)}" stroke="{blend(apron, "#000000", .2)}" stroke-width="{F(1.2 * u)}"/>')
    # torso: shoulders to hips, shaded on the right, lit edge on the left
    tw = sh_w
    wy = hip_y - 9
    torso = (f"M{F(x - tw * u)} {F(foot + (sh_y + 4) * u)}C{F(x - tw * u)} {F(foot + sh_y * u)} {F(x - 4 * u)} {F(foot + (sh_y - 1) * u)} {F(x)} {F(foot + (sh_y - 1) * u)}"
             f"C{F(x + 4 * u)} {F(foot + (sh_y - 1) * u)} {F(x + tw * u)} {F(foot + sh_y * u)} {F(x + tw * u)} {F(foot + (sh_y + 4) * u)}"
             f"L{F(x + (tw - 2.4) * u)} {F(foot + wy * u)}Q{F(x + (tw - 1.6) * u)} {F(foot + (hip_y - 3) * u)} {F(x + (tw - 1.4) * u)} {F(foot + hip_y * u)}"
             f"Q{F(x)} {F(foot + (hip_y + 2) * u)} {F(x - (tw - 1.4) * u)} {F(foot + hip_y * u)}Q{F(x - (tw - 1.6) * u)} {F(foot + (hip_y - 3) * u)} {F(x - (tw - 2.4) * u)} {F(foot + wy * u)}z")
    o.append(f'<path d="{torso}" fill="{top}" stroke="{blend(top, "#000000", .38)}" stroke-width="{F(.7 * u)}"/>')
    o.append(f'<path d="M{F(x + 3 * u)} {F(foot + (sh_y + .5) * u)}q{F((tw - 3) * u)} {F(.5 * u)} {F((tw - 3) * u)} '
        f'{F(1.5 * u)}l{F(-2 * u)} {F((hip_y - sh_y - 2) * u)}q{F(-5 * u)} {F(1.6 * u)} {F(-(tw - 5) * u)} {F(1.6 * u)}z" fill="#000" opacity=".17"/>')
    o.append(f'<path d="M{F(x - (tw - 1) * u)} {F(foot + (sh_y + 3) * u)}l{F(1.6 * u)} {F((hip_y - sh_y - 4) * u)}" stroke="{top_l}" stroke-width="{F(1.4 * u)}" opacity=".7"/>')
    o.append(f'<path d="M{F(x - 1.5 * u)} {F(foot + (sh_y + 10) * u)}q{F(-2 * u)} {F(8 * u)} 0 {F(16 * u)}M{F(x + 4 * u)} '
        f'{F(foot + (sh_y + 6) * u)}q{F(2 * u)} {F(8 * u)} {F(-1 * u)} {F(18 * u)}" stroke="{top_d}" stroke-width="{F(.6 * u)}" fill="none" opacity=".6"/>')
    if coat is not None:
        o.append(f'<path d="M{F(x)} {F(foot + (sh_y + 2) * u)}V{F(foot + coat * u)}" stroke="{top_d}" stroke-width="{F(.8 * u)}"/>'
                 + "".join(f'<circle cx="{F(x + 1.4 * u)}" cy="{F(foot + (sh_y + 8 + k * 8) * u)}" r="{F(.8 * u)}" fill="{top_d}"/>' for k in range(3)))
    if belt:
        o.append(f'<path d="M{F(x - (tw - 2.2) * u)} {F(foot + (hip_y - 1) * u)}q{F((tw - 2) * u)} {F(1.6 * u)} {F(2 * (tw - 2.2) * u)} 0" stroke="{belt}" stroke-width="{F(2 * u)}" fill="none"/>')
    if collar:
        o.append(f'<path d="M{F(x - 4 * u)} {F(foot + (sh_y - .6) * u)}l{F(4 * u)} {F(5 * u)} {F(4 * u)} {F(-5 * u)}l{F(-4 * u)} {F(2 * u)}z" fill="{nightc(collar, dark)}"/>')
    else:
        o.append(f'<path d="M{F(x - 3 * u)} {F(foot + (sh_y - .4) * u)}q{F(3 * u)} {F(3.4 * u)} {F(6 * u)} 0" fill="{skin_c}"/>')
    # arms: upper arm to elbow, forearm to hand, sleeve shading, hand
    hands = {}
    for side, ps in (("right", pose[0]), ("left", pose[1])):
        sg = 1 if side == "right" else -1
        sx, sy = x + sg * (tw - 1.6) * u, foot + (sh_y + 2) * u
        hx, hy = P(*_hand(side, ps, child))
        ex = (sx + hx) / 2 + sg * 3.2 * u
        ey = (sy + hy) / 2 + 2 * u
        sl = nightc(sleeves, dark) if sleeves else top
        bare = sleeves == "bare"
        c = skin_c if bare else (sl if side == "left" else blend(sl, "#000000", .12))
        w = (3.6 if child else 3.8) * u
        arm = f"M{F(sx)} {F(sy)}L{F(ex)} {F(ey)}L{F(hx)} {F(hy)}"
        o.append(f'<path d="{arm}" stroke="{blend(c, "#000000", .38)}" stroke-width="{F(w + 1.3 * u)}" stroke-linecap="round" stroke-linejoin="round" '
            f'fill="none"/><path d="{arm}" stroke="{c}" stroke-width="{F(w)}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
        if not bare:
            cx_, cy_ = hx + (ex - hx) * .16, hy + (ey - hy) * .16
            o.append(f'<path d="M{F(cx_)} {F(cy_)}L{F(hx + (ex - hx) * .22)} {F(hy + (ey - hy) * .22)}" stroke="{blend(c, "#000000", .25)}" stroke-width="{F(w + .4 * u)}"/>')
        o.append(f'<path d="M{F(sx)} {F(sy)}L{F(ex)} {F(ey)}" stroke="#fff" stroke-width="{F(w * .25)}" stroke-linecap="round" opacity=".12" transform="translate({F(-w * .25)} 0)"/>')
        o.append(f'<ellipse cx="{F(hx)}" cy="{F(hy)}" rx="{F(1.9 * u)}" ry="{F(2.3 * u)}" fill="url(#fskin{sk})" stroke="{blend(skin_c, "#000000", .3)}" stroke-width="{F(.35 * u)}"/><path '
            f'd="M{F(hx - sg * 1.6 * u)} {F(hy - .6 * u)}q{F(-sg * 1 * u)} {F(1.2 * u)} {F(-sg * .2 * u)} {F(2 * u)}" stroke="{blend(skin_c, "#000000", .3)}" stroke-width="{F(.35 * u)}" fill="none"/>')
        hands[side] = (hx, hy)
    if scarf:
        sc = nightc(scarf, dark)
        o.append(f'<path d="M{F(x - 5 * u)} {F(foot + (sh_y - 2) * u)}q{F(5 * u)} {F(3 * u)} {F(10 * u)} 0v{F(3.4 * u)}q{F(-5 * u)} {F(3 * u)} {F(-10 * u)} 0z" '
            f'fill="{sc}"/><path d="M{F(x - 3.4 * u)} {F(foot + (sh_y + 1) * u)}l{F(-1.6 * u)} {F(11 * u)}h{F(3.6 * u)}l{F(.6 * u)} {F(-10 * u)}z" fill="{blend(sc, "#000000", .2)}"/>')
    # head: neck, ears, face, features
    hy = foot + head_y * u
    o.append(f'<rect x="{F(x - 1.8 * u)}" y="{F(hy + hry * .7 * u)}" width="{F(3.6 * u)}" height="{F((sh_y - head_y - hry * .7) * u)}" '
        f'fill="{skin_c}"/><rect x="{F(x - 1.8 * u)}" y="{F(hy + hry * .7 * u)}" width="{F(3.6 * u)}" height="{F(1.6 * u)}" fill="#000" opacity=".15"/>')
    o.append(f'<ellipse cx="{F(x - hrx * u)}" cy="{F(hy + .6 * u)}" rx="{F(1.1 * u)}" ry="{F(1.7 * u)}" fill="{skin_c}"/>'
        f'<ellipse cx="{F(x + hrx * u)}" cy="{F(hy + .6 * u)}" rx="{F(1.1 * u)}" ry="{F(1.7 * u)}" fill="{blend(skin_c, "#000000", .1)}"/>')
    o.append(f'<path d="M{F(x - hrx * u)} {F(hy - hry * .2 * u)}C{F(x - hrx * u)} {F(hy - hry * 1.05 * u)} {F(x + hrx * u)} {F(hy - hry * 1.05 * u)} {F(x + hrx * u)} {F(hy - hry * .2 * u)}'
             f'C{F(x + hrx * u)} {F(hy + hry * .55 * u)} {F(x + hrx * .5 * u)} {F(hy + hry * u)} {F(x)} {F(hy + hry * u)}C{F(x - hrx * .5 * u)} {F(hy + hry * u)} {F(x - hrx * u)} {F(hy + hry * .55 * u)} {F(x - hrx * u)} {F(hy - hry * .2 * u)}z"'
             f' fill="url(#fskin{sk})" stroke="{blend(skin_c, "#000000", .32)}" stroke-width="{F(.35 * u)}"/>')
    e = hrx * .38 * u
    ey_ = hy + (.4 if child else .2) * u
    er = (1.05 if child else .75) * u
    for ex_ in (x - e, x + e):
        o.append(f'<ellipse cx="{F(ex_)}" cy="{F(ey_)}" rx="{F(er * 1.25)}" ry="{F(er)}" fill="#fff"/><circle cx="{F(ex_ + .15 * u)}" cy="{F(ey_)}" r="{F(er * .75)}" fill="#4a3424"/><circle cx="{F(ex_ - .15 * u)}" '
            f'cy="{F(ey_ - .3 * u)}" r="{F(er * .25)}" fill="#fff"/><path d="M{F(ex_ - er * 1.4)} {F(ey_ - er * 1.9)}q{F(er * 1.4)} {F(-er * .8)} {F(er * 2.8)} 0" stroke="{hair}" stroke-width="{F(.55 * u)}" fill="none"/>')
    o.append(f'<path d="M{F(x + .2 * u)} {F(hy + .4 * u)}q{F(1.1 * u)} {F(2.2 * u)} {F(-.4 * u)} {F(2.6 * u)}" stroke="#000" stroke-width="{F(.45 * u)}" fill="none" opacity=".25"/>')
    my = hy + hry * .5 * u
    if smile:
        o.append(f'<path d="M{F(x - 1.8 * u)} {F(my)}q{F(1.8 * u)} {F(1.6 * u)} {F(3.6 * u)} 0q{F(-1.8 * u)} {F(.6 * u)} {F(-3.6 * u)} 0z" fill="#9a3a32"/>')
    else:
        o.append(f'<path d="M{F(x - 1.6 * u)} {F(my + .3 * u)}h{F(3.2 * u)}" stroke="#9a4a3a" stroke-width="{F(.55 * u)}"/>')
    o.append(f'<ellipse cx="{F(x - hrx * .6 * u)}" cy="{F(hy + hry * .3 * u)}" rx="{F(1.4 * u)}" ry="{F(.9 * u)}" fill="#e06a5a" opacity=".3"/>'
        f'<ellipse cx="{F(x + hrx * .6 * u)}" cy="{F(hy + hry * .3 * u)}" rx="{F(1.4 * u)}" ry="{F(.9 * u)}" fill="#e06a5a" opacity=".3"/>')
    if beard:
        b = nightc(beard, dark, .15)
        o.append(f'<path d="M{F(x - hrx * u)} {F(hy + 1 * u)}q{F(.4 * u)} {F(hry * 1.1 * u)} {F(hrx * u)} {F(hry * 1.15 * u)}q{F(hrx * .9 * u)} 0 {F(hrx * u)} {F(-hry * 1.15 * u)}'
                 f'q{F(-1 * u)} {F(3 * u)} {F(-3 * u)} {F(3.4 * u)}q{F(-hrx * .45 * u)} {F(-1.6 * u)} {F(-hrx * .7 * u)} 0q{F(-2 * u)} {F(-.4 * u)} {F(-3 * u)} '
                 f'{F(-3.4 * u)}z" fill="{b}"/><path d="M{F(x - 2.6 * u)} {F(my - .6 * u)}q{F(2.6 * u)} {F(-1.6 * u)} {F(5.2 * u)} 0" stroke="{b}" stroke-width="{F(1.2 * u)}" fill="none"/>')
    o.append(_hair(x, hy, hrx * u, hry * u, hair, hair_style, u))
    if hat:
        o.append(_hat(x, hy, hrx * u, hry * u, hat, u, dark))
    if hold:
        o.append(hold(hands["right"], hands["left"], u))
    return "".join(o)


def _hand(side, pose, child):
    if isinstance(pose, tuple):
        dx, y = pose
    else:
        dx, y = ARMS[pose]
        if child:
            y = y * .9 + 2
    sg = 1 if side == "right" else -1
    return (sg * (11 + dx), y)


def _hair(x, hy, rx, ry, c, style, u):
    hi = blend(c, "#ffffff", .25)
    if style == "bald":
        return (f'<path d="M{F(x - rx)} {F(hy)}q{F(-.4 * u)} {F(-3 * u)} {F(1 * u)} {F(-4 * u)}v{F(5 * u)}zM{F(x + rx)} {F(hy)}q{F(.4 * u)} {F(-3 * u)} {F(-1 * u)} '
            f'{F(-4 * u)}v{F(5 * u)}z" fill="{c}"/><ellipse cx="{F(x - rx * .3)}" cy="{F(hy - ry * .7)}" rx="{F(rx * .35)}" ry="{F(ry * .15)}" fill="#fff" opacity=".2"/>')
    cap = (f'<path d="M{F(x - rx * 1.06)} {F(hy + ry * .1)}q{F(-.3 * u)} {F(-ry * 1.25)} {F(rx * 1.06)} {F(-ry * 1.16)}q{F(rx * 1.3)} {F(.1 * u)} {F(rx * 1.06)} {F(ry * 1.16)}'
           f'q{F(-rx * .5)} {F(-ry * .7)} {F(-rx * 1.3)} {F(-ry * .55)}q{F(-rx * .6)} {F(.3 * u)} {F(-rx * .82)} {F(ry * .55)}z" fill="{c}"/>')
    shine = f'<path d="M{F(x - rx * .5)} {F(hy - ry * .85)}q{F(rx * .4)} {F(-ry * .2)} {F(rx * .8)} 0" stroke="{hi}" stroke-width="{F(.7 * u)}" fill="none" opacity=".6"/>'
    if style == "bun":
        return f'<circle cx="{F(x + rx * .2)}" cy="{F(hy - ry * 1.15)}" r="{F(rx * .45)}" fill="{c}"/>' + cap + shine
    if style == "ponytail":
        return f'<path d="M{F(x + rx * .8)} {F(hy - ry * .5)}q{F(rx * .9)} {F(ry * .4)} {F(rx * .5)} {F(ry * 1.6)}q{F(-rx * .2)} {F(-ry * .8)} {F(-rx * .7)} {F(-ry * 1.2)}z" fill="{c}"/>' + cap + shine
    if style == "curly":
        return "".join(f'<circle cx="{F(x + rx * math.cos(a) * 1.02)}" cy="{F(hy - ry * .25 + ry * math.sin(a) * .95)}" r="{F(rx * .32)}" fill="{c}"/>'
                       for a in [math.pi + k * math.pi / 8 for k in range(9)]) + cap
    if style == "braids":
        return cap + "".join(f'<path d="M{F(x + s * rx * .95)} {F(hy)}v{F(ry * 1.6)}" stroke="{c}" stroke-width="{F(rx * .35)}" stroke-dasharray="{F(1 * u)} {F(.3 * u)}"/>' for s in (-1, 1)) + shine
    return cap + shine


def _hat(x, hy, rx, ry, kind, u, dark):
    t = hy - ry * .7
    if kind == "cap":
        return (f'<path d="M{F(x - rx * 1.08)} {F(t + 1 * u)}q{F(rx * 1.08)} {F(-ry * 1.1)} {F(rx * 2.16)} 0z" fill="{nightc("#2a4a8a", dark)}"/>'
            f'<path d="M{F(x + rx * .2)} {F(t + 1 * u)}h{F(rx * 1.6)}q{F(-.3 * u)} {F(1.4 * u)} {F(-rx * 1.6)} {F(1 * u)}z" fill="{nightc("#1a3466", dark)}"/>')
    if kind == "beret":
        return (f'<path d="M{F(x - rx * 1.25)} {F(t + 1.4 * u)}q{F(-.5 * u)} {F(-ry * .9)} {F(rx * 1.3)} {F(-ry * .75)}q{F(rx * 1.3)} {F(.3 * u)} {F(rx * 1.1)} {F(ry * .75)}q{F(-rx * 1.2)} '
            f'{F(-.8 * u)} {F(-rx * 2.4)} 0z" fill="{nightc("#1e2028", dark)}"/><path d="M{F(x)} {F(t - ry * .55)}v{F(-1.2 * u)}" stroke="#1e2028" stroke-width="{F(.6 * u)}"/>')
    if kind == "bonnet":
        return (f'<path d="M{F(x - rx * 1.1)} {F(t + 1.8 * u)}q{F(-.2 * u)} {F(-ry * 1.25)} {F(rx * 1.1)} {F(-ry * 1.3)}q{F(rx * 1.3)} 0 {F(rx * 1.1)} {F(ry * 1.3)}z" fill="{nightc("#c83a3a", dark)}"/><path d="M{F(x - rx * 1.15)} '
            f'{F(t + .2 * u)}q{F(rx * 1.15)} {F(-1.4 * u)} {F(rx * 2.3)} 0v{F(2.4 * u)}q{F(-rx * 1.15)} {F(-1.4 * u)} {F(-rx * 2.3)} 0z" fill="{nightc("#9a2626", dark)}"/><circle cx="{F(x)}" cy="{F(t - ry * 1.2)}" r="{F(rx * .38)}" fill="#f4efe6"/>')
    if kind == "tyrolean":
        g = nightc("#3a4a2a", dark)
        return (f'<path d="M{F(x - rx * 1.7)} {F(t + 1 * u)}q{F(rx * 1.7)} {F(-1.6 * u)} {F(rx * 3.4)} 0q{F(-rx * 1.7)} {F(1.6 * u)} {F(-rx * 3.4)} 0z" '
            f'fill="{g}"/><path d="M{F(x - rx * .95)} {F(t + .4 * u)}l{F(.6 * u)} {F(-ry * .9)}q{F(rx * .35)} {F(-1 * u)} {F(rx * .7)} {F(.6 * u)}q{F(rx * .35)} {F(-1.6 * u)} '
            f'{F(rx * .7)} {F(-.6 * u)}l{F(.6 * u)} {F(ry * .9)}z" fill="{g}"/><path d="M{F(x - rx * .95)} {F(t - .4 * u)}h{F(rx * 1.9)}" stroke="#a8241e" '
            f'stroke-width="{F(.9 * u)}"/><path d="M{F(x + rx * .7)} {F(t - .6 * u)}q{F(2 * u)} {F(-4 * u)} {F(1 * u)} {F(-8 * u)}" stroke="#6a5a3a" stroke-width="{F(.8 * u)}" fill="none"/>')
    if kind == "crown":
        pts = "".join(f"l{F(rx * .4)} {F(-3.4 * u)}l{F(rx * .4)} {F(3.4 * u)}" for _ in range(3))
        return (f'<path d="M{F(x - rx * 1.2)} {F(t + 1.6 * u)}v{F(-3 * u)}{pts}v{F(3 * u)}z" fill="url(#goldh)"/>'
                f'<path d="M{F(x - rx * 1.2)} {F(t + .2 * u)}h{F(rx * 2.4)}" stroke="#a87e22" stroke-width="{F(.4 * u)}"/>'
                + "".join(f'<circle cx="{F(x - rx * .8 + k * rx * .8)}" cy="{F(t - 2.2 * u)}" r="{F(.6 * u)}" fill="{c}"/>' for k, c in enumerate(("#c8202a", "#2a7ac8", "#2a9a4a"))))
    if kind == "candles":
        o = (f'<path d="M{F(x - rx * 1.25)} {F(t + 1.2 * u)}q{F(rx * 1.25)} {F(-2 * u)} {F(rx * 2.5)} 0q{F(-rx * 1.25)} {F(1 * u)} {F(-rx * 2.5)} 0z" fill="#2f6a3a"/>'
             + "".join(f'<path d="M{F(x - rx * 1.2 + k * rx * .4)} {F(t + .4 * u)}l{F(.8 * u)} {F(-.8 * u)}l{F(.8 * u)} {F(.8 * u)}" stroke="#4a8a4a" stroke-width="{F(.6 * u)}" fill="none"/>' for k in range(6)))
        for k in range(5):
            cx = x - rx * .9 + k * rx * .45
            o += f'<rect x="{F(cx - .6 * u)}" y="{F(t - 6 * u)}" width="{F(1.2 * u)}" height="{F(6 * u)}" fill="#fbf6e6"/>'
            o += flame(cx, t - 6 * u, .45 * u, k)
        return o
    if kind == "cone":
        return (f'<path d="M{F(x - rx * 1.05)} {F(t + 1.4 * u)}l{F(rx * 1.05)} {F(-16 * u)}l{F(rx * 1.05)} {F(16 * u)}z" fill="#f6f4ee"/>'
                f'<path d="M{F(x)} {F(t - 14.6 * u)}l{F(rx * 1.05)} {F(16 * u)}h{F(-rx * .6)}z" fill="#000" opacity=".1"/>'
                + "".join(f'<path d="M{F(x + dx * u)} {F(t + dy * u)}l.6-1.4.6 1.4-1.5-.9h1.8z" fill="#e2b84a" transform="scale(1)"/>' for dx, dy in ((-1, -4), (1.4, -8), (-.4, -11.5))))
    if kind == "chef":
        return (f'<rect x="{F(x - rx * .95)}" y="{F(t - 3 * u)}" width="{F(rx * 1.9)}" height="{F(3.6 * u)}" fill="#f4f4f0"/><path d="M{F(x - rx * 1.1)} '
            f'{F(t - 2.6 * u)}q{F(-rx * .3)} {F(-6 * u)} {F(rx * .6)} {F(-6 * u)}q{F(rx * .5)} {F(-3 * u)} {F(rx)} 0q{F(rx * .9)} {F(-1 * u)} {F(rx * .6)} {F(6 * u)}z" fill="#fbfbf8"/>')
    if kind == "wreath":
        return "".join(f'<circle cx="{F(x - rx * 1.05 + k * rx * .3)}" cy="{F(t + 1 * u - math.sin(k / 7 * math.pi) * 1.6 * u)}" r="{F(1 * u)}" fill="{["#f2f2f2", "#f6c8d8", "#ffd86a", "#c8a8e8"][k % 4]}"/>' for k in range(8))
    if kind == "straw":
        return (f'<path d="M{F(x - rx * 1.9)} {F(t + 1.4 * u)}q{F(rx * 1.9)} {F(-2.4 * u)} {F(rx * 3.8)} 0q{F(-rx * 1.9)} {F(1.6 * u)} {F(-rx * 3.8)} 0z" fill="#e2c27a"/><path d="M{F(x - rx * .9)} '
            f'{F(t + .4 * u)}q{F(rx * .9)} {F(-ry * 1.3)} {F(rx * 1.8)} 0z" fill="#d8b468"/><path d="M{F(x - rx * .9)} {F(t - .2 * u)}h{F(rx * 1.8)}" stroke="#2a4a8a" stroke-width="{F(.9 * u)}"/>')
    if kind == "flatcap":
        return (f'<path d="M{F(x - rx * 1.1)} {F(t + 1 * u)}q{F(rx * .4)} {F(-ry * .9)} {F(rx * 1.4)} {F(-ry * .8)}q{F(rx * .9)} {F(.2 * u)} {F(rx * .9)} {F(ry * .5)}l{F(rx * .5)} {F(ry * .35)}z" fill="{nightc("#5a5048", dark)}"/>')
    if kind == "party":
        return (f'<path d="M{F(x - rx * .7)} {F(t + .4 * u)}l{F(rx * .7)} {F(-12 * u)}l{F(rx * .7)} {F(12 * u)}z" fill="#e8437a"/><path d="M{F(x - rx * .35)} '
            f'{F(t - 5 * u)}l{F(rx * .7)} {F(-1 * u)}M{F(x - rx * .5)} {F(t - 2 * u)}l{F(rx)} {F(-1.4 * u)}" stroke="#ffd86a" stroke-width="{F(.8 * u)}"/>')
    return ""


def room(dark, wall, wall2, floor, floor2, wx=-10, wy=110, ww=160, wh=170, outside=None, stripes=True):
    """An interior: papered wall, a window on the outside (`outside(wx, wy, ww, wh)` draws the
    view), curtains, wooden floor with boards and a skirting board."""
    o = f'<rect x="-360" y="0" width="1080" height="400" fill="{big(wall)}"/>'
    if stripes:
        o += f'<path d="{"".join(f"M{x} 0v400" for x in range(-360, 720, 20))}" stroke="{wall2}" stroke-width="6"/>'
    o += '<rect x="-360" y="0" width="1080" height="400" fill="url(#roomlight)"/>'
    o += f'<rect x="-360" y="380" width="1080" height="100" fill="{big(floor)}"/>'
    o += "".join(f'<path d="M-360 {380 + k * 14 + k * k}H720" stroke="{floor2}" stroke-width="1.2"/>' for k in range(7))
    o += "".join(f'<path d="M{-360 + k * 60 + (k % 3) * 17} {380 + (k % 7) * 14}v14" stroke="{floor2}" stroke-width="1"/>' for k in range(18))
    o += f'<rect x="-360" y="372" width="1080" height="10" fill="{blend(wall, "#ffffff", .5) if not dark else blend(wall, "#ffffff", .2)}"/><path d="M-360 382H720" stroke="#000" stroke-width="1.4" opacity=".15"/>'
    o += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="url(#outside)"/>'
    if outside:
        o += outside(wx, wy, ww, wh)
    fr = "#fbfaf6" if not dark else "#b8b4c4"
    o += (f'<path d="M{wx} {wy}h{ww}v{wh}h{-ww}zM{wx + ww / 2} {wy}v{wh}M{wx} {wy + wh * .42}h{ww}" stroke="{fr}" stroke-width="6" fill="none"/><path d="M{wx + 8} {wy + wh - 8}L{wx + 60} {wy + 10}h16L{wx + 24} {wy + wh - 8}z" '
          f'fill="#fff" opacity="{.12 if not dark else .05}"/><rect x="{wx - 12}" y="{wy + wh}" width="{ww + 24}" height="9" fill="{fr}"/><path d="M{wx - 12} {wy + wh + 9}h{ww + 24}" stroke="#000" stroke-width="2" opacity=".12"/>')
    return o


def curtains(wx, wy, ww, wh, c, dark):
    c = nightc(c, dark)
    o = f'<path d="M{wx - 40} {wy - 16}h{ww + 80}" stroke="#6a4a30" stroke-width="3.4"/>'
    for side in (-1, 1):
        cx0 = wx - 24 if side < 0 else wx + ww + 24
        o += (f'<path d="M{cx0 - 20} {wy - 14}h40c-6 70 -2 150 {side * -12} {wh + 30}l-28 6c-4 -80 -12 -150 -12 -{wh + 36}z" fill="{c}"/>'
              + "".join(f'<path d="M{cx0 - 12 + k * 8} {wy - 12}c-2 70 {k} 150 {-4 + k} {wh + 30}" stroke="{blend(c, "#000000", .3) if k % 2 else blend(c, "#ffffff", .2)}" stroke-width="2" opacity=".5" fill="none"/>' for k in range(4)))
    return o


def table(x0, x1, y, cloth, dark, leg="#6a4428"):
    """A table seen slightly from above: a cloth with a hanging hem and folds, two legs."""
    cl = nightc(cloth, dark, .2)
    o = (f'<path d="M{x0 + 16} {y + 40}v66M{x1 - 16} {y + 40}v66" stroke="{nightc(leg, dark)}" stroke-width="7"/>'
         f'<path d="M{x0} {y}h{x1 - x0}l6 44q{-(x1 - x0) / 2 - 6:.0f} 6 {-(x1 - x0) - 12} 0z" fill="{cl}"/>'
         f'<path d="M{x0} {y}h{x1 - x0}l6 44q{-(x1 - x0) / 2 - 6:.0f} 6 {-(x1 - x0) - 12} 0z" fill="url(#clothsh)"/>'
         + "".join(f'<path d="M{x0 + k * (x1 - x0) / 6:.0f} {y + 2}q{-2 + k * .6:.1f} 22 {-4 + k * 1.4:.1f} 44" stroke="{blend(cl, "#000000", .2)}" stroke-width="1.2" fill="none" opacity=".6"/>' for k in range(1, 6))
         + f'<path d="M{x0 - 14} {y - 12}h{x1 - x0 + 28}l-14 12h{-(x1 - x0)}z" fill="{blend(cl, "#ffffff", .2)}"/>')
    return o


def plate(x, y, w):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w * .28:.1f}" fill="#e8e6e0"/><ellipse cx="{x}" cy="{y - .6:.1f}" rx="{w * .8:.1f}" ry="{w * .2:.1f}" fill="#fbfaf6"/>')


def candle(x, y, h, c, i, lit=True):
    o = (f'<rect x="{F(x - 2)}" y="{F(y - h)}" width="4" height="{F(h)}" fill="{c}"/><rect x="{F(x - 2)}" y="{F(y - h)}" width="1.4" height="{F(h)}" fill="#fff" opacity=".35"/>'
         f'<path d="M{F(x)} {F(y - h)}v-2" stroke="#2a2420" stroke-width=".7"/>')
    return o + (flame(x, y - h - 1.4, .8, i) if lit else "")


def string_lights(x0, y0, x1, y1, sag, n, dark):
    return fairy(x0, y0, x1, y1, sag, n, "#3a3a3a", ["#ffe08a", "#fff4c8", "#ffc861"], dark, .9)


def room_defs(dark, out_top, out_bottom, warm="#fff2d8"):
    """Light falling in from the window on the left, fading across the room, and the outside view."""
    return (lin("outside", [(0, out_top), (1, out_bottom)])
            + f'<linearGradient id="roomlight" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{warm if not dark else "#000"}" stop-opacity="{.25 if not dark else .3}"/>'
                f'<stop offset=".5" stop-color="{warm if not dark else "#000"}" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="{.12 if not dark else .05}"/></linearGradient>'
            '<linearGradient id="clothsh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".12"/>'
            '<stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient>')


def bare_tree(x, base, h, c, snow=None):
    """A leafless tree: trunk and forking branches drawn with tapering strokes."""
    r = random.Random(int(x * 7 + h))
    o = []

    def br(x0, y0, ang, ln, w, d):
        x1, y1 = x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln
        o.append(f'<path d="M{F(x0)} {F(y0)}L{F(x1)} {F(y1)}" stroke="{c}" stroke-width="{F(w)}" stroke-linecap="round"/>')
        if snow and d < 3 and w > 1.4:
            o.append(f'<path d="M{F(x0)} {F(y0 - w * .4)}L{F(x1)} {F(y1 - w * .4)}" stroke="{snow}" stroke-width="{F(w * .4)}" stroke-linecap="round"/>')
        if d < 5:
            for da in (-.45, .4):
                br(x1, y1, ang + da + r.uniform(-.15, .15), ln * r.uniform(.62, .78), w * .62, d + 1)
    br(x, base, -math.pi / 2, h * .38, h * .07, 0)
    return "".join(o)


def winter_view(dark):
    def view(wx, wy, ww, wh):
        o = ""
        if dark:
            r = random.Random(5)
            o += "".join(f'<circle cx="{F(r.uniform(wx + 4, wx + ww - 4))}" cy="{F(r.uniform(wy + 4, wy + wh * .55))}" r="{F(r.uniform(.4, 1.1))}" fill="#fff"/>' for _ in range(26))
        o += f'<path d="M{wx} {wy + wh * .7}q{ww * .3} -14 {ww * .6} -6t{ww * .4} 2v{wh * .3 + 1}h{-ww}z" fill="{"#f4f7fb" if not dark else "#a8b4cc"}"/>'
        o += bare_tree(wx + ww * .7, wy + wh * .78, wh * .9, "#5a4a42" if not dark else "#1a1a2a", "#fbfcfe" if not dark else "#c8d2e6")
        o += "".join(conifer(wx + 12 + k * 22, wy + wh * .74, 22 + k % 2 * 8, "#4e6e5a" if not dark else "#14223a", "#f4f7fb" if not dark else "#b8c4dc", random.Random(k)) for k in range(3))
        return o
    return view


def star_rays(x, y, r, c):
    """A bright star with four long rays and four short ones (no round glow)."""
    return (f'<path d="M{F(x)} {F(y - r)}L{F(x + r * .08)} {F(y - r * .08)}L{F(x + r)} {F(y)}L{F(x + r * .08)} {F(y + r * .08)}L{F(x)} {F(y + r * 1.6)}L{F(x - r * .08)} {F(y + r * .08)}L{F(x - r)} {F(y)}L{F(x - r * .08)} '
        f'{F(y - r * .08)}z" fill="{c}"/><path d="M{F(x - r * .4)} {F(y - r * .4)}L{F(x + r * .4)} {F(y + r * .4)}M{F(x + r * .4)} {F(y - r * .4)}L{F(x - r * .4)} {F(y + r * .4)}" stroke="{c}" stroke-width=".8" opacity=".7"/>')


def galette(x, y, w, cut=True):
    """A galette des rois: golden puff pastry scored with a leaf pattern, a slice cut out on the
    near side showing the flaky layers and the frangipane."""
    h = w * .32
    o = (f'<ellipse cx="{F(x)}" cy="{F(y + 3)}" rx="{F(w * 1.12)}" ry="{F(h * 1.2)}" fill="#f6f2ea"/><ellipse cx="{F(x)}" cy="{F(y + 2)}" rx="{F(w * 1.02)}" '
        f'ry="{F(h * 1.05)}" fill="#e8e2d6"/><path d="M{F(x - w)} {F(y)}v{F(-6)}a{F(w)} {F(h)} 0 0 1 {F(2 * w)} 0v6a{F(w)} {F(h)} 0 0 1 {F(-2 * w)} 0z" fill="#b06a1e"/>'
         + "".join(f'<path d="M{F(x - w + k * w / 7)} {F(y - 1)}v{F(-4)}" stroke="#e8b45a" stroke-width=".8" opacity=".7"/>' for k in range(1, 14))
         + f'<ellipse cx="{F(x)}" cy="{F(y - 6)}" rx="{F(w)}" ry="{F(h)}" fill="url(#galette)"/>')
    for k in range(-4, 5):  # scored arcs
        o += f'<path d="M{F(x - w * .9)} {F(y - 6 + k * h * .18)}q{F(w * .9)} {F(-h * .35 if k % 2 else h * .35)} {F(w * 1.8)} 0" stroke="#8a4a12" stroke-width=".7" fill="none" opacity=".55"/>'
    o += f'<ellipse cx="{F(x)}" cy="{F(y - 6)}" rx="{F(w)}" ry="{F(h)}" fill="none" stroke="#8a4a12" stroke-width="1"/>'
    o += f'<ellipse cx="{F(x - w * .35)}" cy="{F(y - 6 - h * .4)}" rx="{F(w * .3)}" ry="{F(h * .2)}" fill="#fff6d0" opacity=".35"/>'
    if cut:
        o += (f'<path d="M{F(x)} {F(y - 6)}L{F(x + w * .5)} {F(y - 6 + h * .87)}v6L{F(x)} {F(y)}z" fill="#f2d48a"/><path '
            f'd="M{F(x)} {F(y - 6)}L{F(x - w * .1)} {F(y - 6 + h)}v6L{F(x)} {F(y)}z" fill="#e8c070"/><path d="M{F(x)} {F(y - 6)}L{F(x + w * .5)} '
              f'{F(y - 6 + h * .87)}L{F(x - w * .1)} {F(y - 6 + h)}z" fill="#e8e2d6"/><path d="M{F(x)} {F(y - 3)}L{F(x + w * .5)} {F(y - 3 + h * .87)}M{F(x)} {F(y - 4.5)}L{F(x + w * .5)} {F(y - 4.5 + h * .87)}" stroke="#c89040" stroke-width=".6"/>')
    return o


def paper_crown_flat(x, y, s):
    pts = "".join(f"l{F(3 * s)} {F(-6 * s)}l{F(3 * s)} {F(6 * s)}" for _ in range(4))
    return (f'<path d="M{F(x - 12 * s)} {F(y)}v{F(-4 * s)}{pts}v{F(4 * s)}z" fill="url(#goldh)"/><path d="M{F(x - 12 * s)} {F(y - 2 * s)}h{F(24 * s)}" stroke="#a87e22" stroke-width="{F(.5 * s)}"/>'
            + "".join(f'<circle cx="{F(x - 9 * s + k * 6 * s)}" cy="{F(y - 5.5 * s)}" r="{F(.9 * s)}" fill="{c}"/>' for k, c in enumerate(("#c8202a", "#2a7ac8", "#2a9a4a", "#c8202a"))))


def santon_king(x, base, robe, mantle, skin, gift, s=1):
    """A small Provençal santon: one of the three kings carrying a gift."""
    return (f'<path d="M{F(x - 5 * s)} {F(base)}l{F(1.4 * s)} {F(-16 * s)}h{F(7.2 * s)}l{F(1.4 * s)} {F(16 * s)}z" fill="{robe}"/><path d="M{F(x - 6 * s)} {F(base)}l{F(2 * s)} {F(-17 * s)}l{F(3 * s)} '
        f'{F(-1 * s)}l{F(-2 * s)} {F(18 * s)}z" fill="{mantle}"/><circle cx="{F(x)}" cy="{F(base - 19.5 * s)}" r="{F(3 * s)}" fill="{skin}"/><path d="M{F(x - 3 * s)} {F(base - 21.5 * s)}l{F(1 * s)} '
        f'{F(-3 * s)} {F(1 * s)} {F(1.6 * s)} {F(1 * s)} {F(-2.4 * s)} {F(1 * s)} {F(2.4 * s)} {F(1 * s)} {F(-1.6 * s)} {F(1 * s)} {F(3 * s)}z" fill="#e2b84a"/><rect x="{F(x + 2.6 * s)}" '
        f'y="{F(base - 12 * s)}" width="{F(4 * s)}" height="{F(3.4 * s)}" fill="{gift}"/><rect x="{F(x + 2.6 * s)}" y="{F(base - 12 * s)}" width="{F(4 * s)}" height="{F(.8 * s)}" fill="#fff" opacity=".4"/>')


def epiphany(dark):
    wall, wall2, floor, floor2 = (("#f3e6d2", "#ecdcc4", "#b98a58", "#9a6e42") if not dark else ("#3a2e40", "#342838", "#4e3626", "#3e2a1e"))
    defs = room_defs(dark, "#c8d8ea" if not dark else "#0a1030", "#eef2f8" if not dark else "#1e2a52") + common_defs(dark, "#6a5040")
    defs += SC.rad("galette", [(0, "#f2c060", 1), (.7, "#d89236", 1), (1, "#b06a1e", 1)])
    o = room(dark, wall, wall2, floor, floor2, wx=-20, wy=100, ww=170, wh=180, outside=winter_view(dark))
    o += curtains(-20, 100, 170, 180, "#8a2a3a", dark) + FLAMES
    if dark:
        o += star_rays(110, 140, 12, "#fff6d0")
    # a wall shelf with the three kings coming to the crib, a garland of gold paper stars
    o += f'<rect x="250" y="196" width="150" height="6" fill="{nightc("#7a5232", dark)}"/><path d="M256 202l6 10M394 202l-6 10" stroke="{nightc("#5a3a22", dark)}" stroke-width="3"/>'
    o += santon_king(276, 196, "#6a2a8a", "#c83a3a", SKINS[0], "#e2b84a") + santon_king(300, 196, "#2a5a9a", "#e2b84a", SKINS[4], "#8a4a2a") + santon_king(324, 196, "#2a7a4a", "#6a2a8a", SKINS[2], "#c8c8d0")
    o += (f'<path d="M346 196v-20l14-8 14 8v20z" fill="{nightc("#a8845a", dark)}"/><path d="M344 177l16-10 16 10" stroke="{nightc("#6a4a2a", dark)}" stroke-width="2.4" '
        f'fill="none"/><ellipse cx="360" cy="192" rx="7" ry="3" fill="#e2c27a"/><circle cx="360" cy="189" r="2.4" fill="{SKINS[0]}"/>') + star_rays(360, 158, 5, "#e2b84a")
    for i, (x, y, _t) in enumerate(curve_pts(190, 60, 720, 66, 18, 14)):
        o += motion(f'<g>{sway(x, y, 6, 3.6 + i % 3 * .4, i * .3)}<path d="M{F(x)} {F(y)}v8" stroke="#a87e22" stroke-width=".7"/><path d="M{F(x)} {F(y + 6)}l2.4 5.2 5.6.6-4.2 3.8 1.2 5.6-5-2.8-5 2.8 1.2-5.6-4.2-3.8 5.6-.6z" fill="url(#goldh)"/></g>')
    o += cord(190, 60, 720, 66, 18, "#a87e22", .8)
    # the mother behind the table, the table, the galette, crowns, cider
    o += figure(640, 432, 200, "#3a5a8a", "#2a2a3a", SKINS[1], HAIRS[2], pose=("front", "front"), hair_style="bun", dark=dark, cast=False,
                hold=lambda hr, hl, u: "")
    o += table(470, 720, 352, "#f2ece0", dark)
    o += plate(530, 348, 15) + plate(694, 348, 14) + galette(608, 348, 27)
    o += '<path d="M578 354l22-8" stroke="#c8ccd4" stroke-width="1.8" stroke-linecap="round"/><path d="M570 357l9-3.2" stroke="#3a2a22" stroke-width="3" stroke-linecap="round"/>'
    o += paper_crown_flat(668, 346, .6)
    o += (f'<path d="M496 348v-24q0-5 3-6v-8h5v8q3 1 3 6v24z" fill="{nightc("#3a6a2a", dark)}" opacity=".92"/><rect x="497" y="328" width="10" height="9" fill="#f2e6c0"/>'
          f'<path d="M498 322v24" stroke="#fff" stroke-width="1.2" opacity=".35"/>'
          f'<path d="M516 348l-1.4-12h8l-1.4 12z" fill="#fff" opacity=".5"/><path d="M515.4 342h7l-.8 6h-5.4z" fill="#e8b84a" opacity=".8"/>')
    o += candle(654, 348, 14, "#f6f2e6", 1) + candle(556, 348, 12, "#f6f2e6", 2)
    # the child wearing the crown, holding up the fève
    feve = lambda hr, hl, u: (f'<ellipse cx="{F(hr[0])}" cy="{F(hr[1] - 2.6 * u)}" rx="{F(1.6 * u)}" ry="{F(2.2 * u)}" fill="#f6f2ea"/>'  # noqa: E731
                              f'<path d="M{F(hr[0] - 1 * u)} {F(hr[1] - 3 * u)}h{F(2 * u)}" stroke="#2a7ac8" stroke-width="{F(.6 * u)}"/>')
    o += figure(452, 462, 128, "#c86a2a", "#2a3a5a", SKINS[3], HAIRS[0], kind="child", pose=("up", "down"), hat="crown", hair_style="curly", dark=dark, hold=feve)
    return svg(o, defs)


def crepe_pan(x, y, s, dark):
    return (f'<path d="M{F(x - 3 * s)} {F(y + 1 * s)}l{F(22 * s)} {F(-4 * s)}" stroke="#2a2420" stroke-width="{F(3.4 * s)}" stroke-linecap="round"/><ellipse cx="{F(x + 38 * s)}" cy="{F(y - 4 * s)}" rx="{F(19 * s)}" ry="{F(5 * s)}" fill="#2a2a2e"/>'
        f'<ellipse cx="{F(x + 38 * s)}" cy="{F(y - 5 * s)}" rx="{F(16 * s)}" ry="{F(3.6 * s)}" fill="#3e3e44"/><path d="M{F(x + 26 * s)} '
        f'{F(y - 6 * s)}q{F(8 * s)} {F(-2 * s)} {F(14 * s)} 0" stroke="#fff" stroke-width="{F(.8 * s)}" opacity=".2" fill="none"/>')


def crepe(rx, ry):
    return (f'<ellipse rx="{F(rx)}" ry="{F(ry)}" fill="#f2c26a"/><ellipse rx="{F(rx * .85)}" ry="{F(ry * .8)}" fill="#e8ae50"/>'
            + "".join(f'<circle cx="{F(rx * .6 * math.cos(a))}" cy="{F(ry * .6 * math.sin(a))}" r="{F(rx * .07)}" fill="#c88a32"/>' for a in (0, 1.3, 2.4, 3.6, 4.7, 5.6)))


def candlemas(dark):
    wall, wall2, floor, floor2 = (("#eef0f0", "#e2e6e6", "#9a7a5a", "#7e6044") if not dark else ("#2a3040", "#262a3a", "#3e3024", "#30241a"))
    defs = room_defs(dark, "#c8d8ea" if not dark else "#0a1030", "#eef2f8" if not dark else "#1e2a52") + common_defs(dark, "#5a5a6a")
    o = room(dark, wall, wall2, floor, floor2, wx=-60, wy=110, ww=160, wh=170, outside=winter_view(dark), stripes=False)
    # white metro tiles behind the worktop, copper pans, a shelf with jars
    tile = "#d8dde2" if not dark else "#3a4050"
    o += f'<path d="{"".join(f"M180 {y}H720" for y in range(190, 300, 12))}" stroke="{tile}" stroke-width="1"/>'
    o += f'<path d="{"".join(f"M{x + (k % 2) * 12} {190 + k * 12}v12" for k in range(9) for x in range(180, 720, 24))}" stroke="{tile}" stroke-width="1"/>'
    o += curtains(-60, 110, 160, 170, "#e8c84a", dark) + FLAMES
    for (cx, r) in ((240, 16), (282, 13), (318, 11)):
        o += (f'<path d="M{cx} 110v{60 - r}" stroke="#6a4a30" stroke-width="1"/><circle cx="{cx}" cy="{170}" r="{r}" fill="{nightc("#c8743a", dark)}"/><circle '
              f'cx="{cx - r * .3}" cy="{170 - r * .3}" r="{r * .45}" fill="#fff" opacity=".18"/><path d="M{cx} {170 - r}v{-8}" stroke="{nightc("#a85a2a", dark)}" stroke-width="3"/>')
    o += '<path d="M110 110H340" stroke="#6a4a30" stroke-width="2"/>'
    # candles of Candlemas on the window sill
    for k in range(4):
        o += candle(-48 + k * 44, 290, 16 + k % 2 * 6, "#f6f0e0", k)
    # worktop and stove
    top = "#d8cdbd" if not dark else "#4a4250"
    o += f'<rect x="180" y="300" width="560" height="84" fill="{nightc("#5a7a8a", dark)}"/><path d="M180 342H740" stroke="#000" stroke-width="1" opacity=".2"/>'
    o += "".join(f'<rect x="{196 + k * 72}" y="{312}" width="60" height="62" rx="2" fill="none" stroke="#000" stroke-width="1" opacity=".18"/><path d="M{220 + k * 72} {320}h12" stroke="#c8c8c8" stroke-width="3"/>' for k in range(7))
    o += f'<rect x="176" y="292" width="568" height="10" fill="{top}"/><path d="M176 292H744" stroke="#fff" stroke-width="1.2" opacity=".5"/>'
    o += '<rect x="560" y="284" width="140" height="8" fill="#2a2a30"/><ellipse cx="600" cy="285" rx="22" ry="3" fill="#1a1a20"/><ellipse cx="660" cy="285" rx="18" ry="3" fill="#1a1a20"/>'
    # on the worktop: batter bowl with a whisk, a stack of crêpes, jam, sugar, eggs
    o += (f'<path d="M210 292q2-22 30-22t30 22z" fill="{nightc("#f2f0ec", dark, .15)}"/><ellipse cx="240" cy="272" rx="28" ry="5" fill="#f6e2a8"/>'
          f'<path d="M226 272l30-30" stroke="#b8bcc4" stroke-width="2"/><path d="M252 246q8-10 12-4q-2 8-12 4z" fill="none" stroke="#b8bcc4" stroke-width="1"/>')
    o += plate(330, 292, 26)
    o += "".join(f'<ellipse cx="330" cy="{288 - k * 2.4}" rx="{21 - k * .2}" ry="5" fill="{["#f2c26a", "#e8ae50"][k % 2]}"/>' for k in range(9))
    o += '<path d="M316 266q14-4 28 0" stroke="#7a1a2a" stroke-width="3" fill="none" stroke-linecap="round"/>'
    o += ('<path d="M380 292v-20h18v20z" fill="#a8243a" opacity=".85"/><rect x="379" y="266" width="20" height="7" fill="#e8e2d6"/><rect x="383" y="278" width="12" '
        'height="8" fill="#f6f2e6"/><path d="M412 292q0-16 12-16t12 16z" fill="#f4f4f0"/><path d="M420 278l4-4 4 4" stroke="#8a8a8a" stroke-width="1" fill="none"/>'
          + "".join(f'<ellipse cx="{462 + k * 11}" cy="{287}" rx="5" ry="6" fill="#efe0c8"/><ellipse cx="{460 + k * 11}" cy="{285}" rx="1.6" ry="2" fill="#fff" opacity=".5"/>' for k in range(3)))
    # the cook flips a crêpe, a coin in the other hand for good luck; a child holds out a plate
    coin = lambda hr, hl, u: (crepe_pan(hr[0], hr[1], u * .9, dark)  # noqa: E731
                              + f'<circle cx="{F(hl[0])}" cy="{F(hl[1] - 2.4 * u)}" r="{F(1.8 * u)}" fill="url(#goldh)"/><circle cx="{F(hl[0])}" cy="{F(hl[1] - 2.4 * u)}" r="{F(1.2 * u)}" fill="none" stroke="#a87e22" stroke-width="{F(.3 * u)}"/>')
    o += figure(560, 458, 208, "#f4f2ee", "#2a3040", SKINS[0], HAIRS[3], pose=((2, -64), "raise"), apron="#c83a3a", dress=-24, hair_style="ponytail", dark=dark, hold=coin)
    o += motion(f'<g transform="translate(643 315)"><animateTransform attributeName="transform" type="translate" values="643 315;647 235;649 220;647 235;643 315;643 315" keyTimes="0;.35;.5;.65;.9;1" '
        f'dur="2.6s" repeatCount="indefinite"/><g><animateTransform attributeName="transform" type="rotate" values="0;180;360;360" keyTimes="0;.45;.9;1" dur="2.6s" repeatCount="indefinite"/>{crepe(18, 6)}</g></g>')
    o += figure(694, 464, 126, "#4a7ac8", "#2a2a3a", SKINS[2], HAIRS[1], kind="child", pose=("front", "front"), hair_style="short", dark=dark,
                hold=lambda hr, hl, u: plate((hr[0] + hl[0]) / 2, hr[1] - 1, 12))
    return svg(o, defs)


def turkey(x, y, s):
    """A roast turkey on its platter: lacquered golden skin, drumsticks with paper frills, herbs."""
    return (f'<ellipse cx="{F(x)}" cy="{F(y + 2 * s)}" rx="{F(44 * s)}" ry="{F(10 * s)}" fill="#e8e6e0"/><ellipse cx="{F(x)}" cy="{F(y + 1 * s)}" rx="{F(38 * s)}" ry="{F(7 * s)}" fill="#fbfaf6"/>'
            + "".join(f'<path d="M{F(x + dx * s)} {F(y)}q{F(3 * s)} {F(-6 * s)} {F(8 * s)} {F(-2 * s)}q{F(-4 * s)} {F(4 * s)} {F(-8 * s)} {F(2 * s)}z" fill="#3a7a3a"/>' for dx in (-36, -30, 24, 30))
            + f'<path d="M{F(x - 30 * s)} {F(y)}q{F(-2 * s)} {F(-30 * s)} {F(30 * s)} {F(-32 * s)}q{F(32 * s)} {F(2 * s)} {F(30 * s)} {F(32 * s)}z" fill="url(#roast)"/><path '
                f'd="M{F(x - 20 * s)} {F(y - 22 * s)}q{F(10 * s)} {F(-8 * s)} {F(22 * s)} {F(-4 * s)}" stroke="#fff6d0" stroke-width="{F(2 * s)}" fill="none" opacity=".35" stroke-linecap="round"/>'
            + "".join(f'<g transform="translate({F(x + sg * 24 * s)} {F(y - 8 * s)}) rotate({sg * 40})"><ellipse rx="{F(7 * s)}" ry="{F(10 * s)}" '
                f'fill="#a85a1a"/><ellipse cx="{F(-2 * s)}" cy="{F(-3 * s)}" rx="{F(3 * s)}" ry="{F(4 * s)}" fill="#d8903a" opacity=".6"/><path d="M0 '
                f'{F(-9 * s)}v{F(-7 * s)}" stroke="#f2e6d0" stroke-width="{F(2.4 * s)}"/><path d="M{F(-2.4 * s)} {F(-16 * s)}h{F(4.8 * s)}v{F(-4 * s)}h{F(-4.8 * s)}z" '
                f'fill="#fff"/><path d="M{F(-2.4 * s)} {F(-18 * s)}h{F(4.8 * s)}" stroke="#d8d8d8" stroke-width="{F(.5 * s)}"/></g>' for sg in (-1, 1)))


def pie(x, y, w, filling, crust="#d8a058"):
    return (f'<path d="M{F(x - w)} {F(y)}l{F(3)} {F(6)}h{F(2 * w - 6)}l{F(3)} {F(-6)}z" fill="#c8c8cc"/><ellipse cx="{F(x)}" cy="{F(y)}" '
        f'rx="{F(w)}" ry="{F(w * .3)}" fill="{crust}"/><ellipse cx="{F(x)}" cy="{F(y)}" rx="{F(w * .82)}" ry="{F(w * .22)}" fill="{filling}"/>'
            + "".join(f'<circle cx="{F(x + w * .9 * math.cos(a))}" cy="{F(y + w * .27 * math.sin(a))}" r="1.6" fill="{blend(crust, "#000000", .15)}"/>' for a in [k * math.pi / 8 for k in range(16)])
            + f'<ellipse cx="{F(x - w * .3)}" cy="{F(y - w * .08)}" rx="{F(w * .25)}" ry="{F(w * .06)}" fill="#fff" opacity=".2"/>')


def autumn_view(dark):
    def view(wx, wy, ww, wh):
        o = f'<path d="M{wx} {wy + wh * .72}q{ww * .5} -10 {ww} -4v{wh * .3}h{-ww}z" fill="{"#8a9a4a" if not dark else "#1e2a1e"}"/>'
        cols = ["#d8642a", "#e89a2a", "#b8402a", "#c8a03a"] if not dark else ["#5a2a1a", "#6a4a1a", "#4a1e14", "#5a4a1e"]
        r = random.Random(9)
        for tx in (wx + 30, wx + 110):
            o += f'<path d="M{tx} {wy + wh * .76}v{-wh * .3}" stroke="{"#4a3424" if not dark else "#14100c"}" stroke-width="5"/>'
            o += "".join(f'<circle cx="{F(tx + r.uniform(-34, 34))}" cy="{F(wy + wh * .3 + r.uniform(-26, 22))}" r="{F(r.uniform(6, 14))}" fill="{cols[k % 4]}"/>' for k in range(26))
        return o
    return view


def thanksgiving(dark):
    wall, wall2, floor, floor2 = (("#efe0c8", "#e6d4b8", "#8a5a34", "#6e4626") if not dark else ("#3a2c28", "#342622", "#3a2618", "#2c1c12"))
    defs = room_defs(dark, "#a8c8e4" if not dark else "#0a1030", "#f2e2c8" if not dark else "#2a2a4a", "#ffe2b0") + common_defs(dark, "#5a4030")
    defs += SC.rad("roast", [(0, "#e8a24a", 1), (.6, "#c06a1e", 1), (1, "#8a400e", 1)])
    o = room(dark, wall, wall2, floor, floor2, wx=-30, wy=100, ww=190, wh=180, outside=autumn_view(dark))
    o += curtains(-30, 100, 190, 180, "#7a3a1a", dark) + FLAMES
    # a framed landscape, a wreath of autumn leaves on the wall, a sideboard
    o += f'<rect x="250" y="120" width="96" height="70" fill="{nightc("#7a5232", dark)}"/><rect x="256" y="126" width="84" height="58" fill="{nightc("#c8d8a8", dark)}"/>'
    o += f'<path d="M256 184l20-24 14 12 16-18 34 30z" fill="{nightc("#c86a2a", dark)}"/><path d="M256 184l30-14 20 8 34-4v10z" fill="{nightc("#7a8a3a", dark)}"/>'
    o += "".join(f'<ellipse cx="{F(400 + 26 * math.cos(a))}" cy="{F(150 + 26 * math.sin(a))}" rx="7" ry="4" transform="rotate({F(math.degrees(a) + 90)} {F(400 + 26 * math.cos(a))} {F(150 + 26 * math.sin(a))})"'
                 f' fill="{nightc(["#d8642a", "#e89a2a", "#b8402a", "#8a6a2a"][k % 4], dark)}"/>' for k, a in enumerate([k * math.pi / 9 for k in range(18)]))
    o += f'<path d="M392 178q8 8 16 0l-2 10-6-4-6 4z" fill="{nightc("#a8242c", dark)}"/>'
    # family: grandfather carving, mother bringing a pie, a child — the table in front of them
    knife = lambda hr, hl, u: (f'<path d="M{F(hr[0])} {F(hr[1])}l{F(8 * u)} {F(4 * u)}" stroke="#c8ccd4" stroke-width="{F(1.4 * u)}" stroke-linecap="round"/>'  # noqa: E731
                               f'<path d="M{F(hl[0])} {F(hl[1])}l{F(6 * u)} {F(5 * u)}" stroke="#8a8a8a" stroke-width="{F(.9 * u)}"/>')
    o += figure(560, 440, 205, "#6a3a2a", "#2a2a30", SKINS[0], HAIRS[6], pose=((-2, -60), (-4, -58)), hair_style="bald", beard="#d8d8d8", collar="#f2f0ea", dark=dark, cast=False, hold=knife)
    piehold = lambda hr, hl, u: pie((hr[0] + hl[0]) / 2, hr[1] - 2 * u, 12 * u, "#c8641e")  # noqa: E731
    o += figure(670, 446, 196, "#2a5a4a", "#2a2a3a", SKINS[2], HAIRS[1], pose=((-4, -60), (-4, -60)), hair_style="long", dark=dark, cast=False, hold=piehold)
    o += table(430, 720, 354, "#f4ecdc", dark, "#4a2e1a")
    o += f'<path d="M430 342H720" stroke="{nightc("#b8402a", dark)}" stroke-width="6" opacity=".6"/>'
    o += turkey(566, 350, .72)
    o += pie(474, 350, 13, "#c8641e") + plate(660, 350, 14)
    o += ('<path d="M628 350q0-11 11-11t11 11z" fill="#f4f4f0"/><ellipse cx="639" cy="339" rx="9.5" ry="2.4" fill="#fbf2d8"/>'
          '<path d="M692 350q0-8 10-8t10 8z" fill="#e8e6e0"/><ellipse cx="702" cy="342" rx="8.5" ry="2.2" fill="#a8142a"/>')
    for (gx, gc) in ((500, "#e88a2a"), (510, "#c8a03a"), (614, "#d8642a")):
        o += f'<ellipse cx="{gx}" cy="346" rx="5.6" ry="4.4" fill="{gc}"/><path d="M{gx} 342v-3" stroke="#4a3a1a" stroke-width="1.4"/><path d="M{gx - 3} 345q3-2 6 0" stroke="#000" stroke-width=".6" fill="none" opacity=".2"/>'
    o += candle(524, 348, 16, "#f6ecd6", 0) + candle(604, 348, 13, "#f6ecd6", 2)
    o += figure(452, 464, 126, "#c8a03a", "#3a3a4a", SKINS[4], HAIRS[0], kind="child", pose=("wave", "down"), hair_style="braids", dress=-22, dark=dark)
    return svg(o, defs)


# ------------------------------------------------------------------------------------- outdoors
def leafy(x, base, h, dark, seed, tones=None, dots=None):
    """A broad tree in full leaf, lit from the top-left."""
    if tones is None:
        tones = ([("#3e6a32", "#5a8a3e", "#86b45a"), ("#4a7a36", "#6a9a46", "#9ac46a")] if not dark
                 else [("#14281a", "#1e3824", "#2a4a30"), ("#16301c", "#22402a", "#2e5236")])
    return SC.crown_tree(x, base, h, "#5a4434" if not dark else "#1e1814", tones, dots or ("#a8d07a" if not dark else "#2e5236"), seed)


def day_sky(dark, top="#8ec2ec", mid="#c8e2f6", low="#f2f4ea", ntop="#08102c", nmid="#1a2450", nlow="#3a3260"):
    return lin("sky", [(0, top), (.6, mid), (1, low)] if not dark else [(0, ntop), (.6, nmid), (1, nlow)])


def meadow(dark, y=330, c=("#7cb85e", "#5e9a44"), nc=("#1e3a24", "#16301c"), seed=1):
    a, b = (c if not dark else nc)
    o = f'<path d="M-360 {y}Q120 {y - 16} 720 {y + 4}V480H-360z" fill="{big(a)}"/>'
    o += f'<path d="M-360 {y + 50}Q200 {y + 30} 720 {y + 60}V480H-360z" fill="{b}" opacity=".5"/>'
    o += grass(seed, y + 6, 478, 260, [blend(a, "#000000", .2), blend(a, "#ffffff", .15), b])
    return o


def grass(seed, y0, y1, n, cols):
    return SC.grass(seed, y0, y1, n, cols)


def butterfly(x, y, c, dur, delay, dx=60):
    wing = (f'<path d="M0 0q-6-8-9-2q-1 5 9 2zM0 0q-5 6-7 3q0-4 7-3z" fill="{c}"><animateTransform attributeName="transform" type="scale" values="1 1;.2 1;1 1" dur=".35s" repeatCount="indefinite"/></path>'
            f'<path d="M0 0q6-8 9-2q1 5-9 2zM0 0q5 6 7 3q0-4-7-3z" fill="{c}"><animateTransform attributeName="transform" type="scale" values="1 1;.2 1;1 1" dur=".35s" repeatCount="indefinite"/></path>'
            '<path d="M0-3v6" stroke="#2a2420" stroke-width="1"/>')
    return motion(f'<g transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" values="{x} '
        f'{y};{x + dx * .5} {y - 20};{x + dx} {y};{x + dx * .5} {y + 12};{x} {y}" dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/>{wing}</g>')


def muguet(x, y, s, dark):
    """A clump of lily of the valley: two broad ribbed leaves and an arching stem of white bells."""
    g1, g2 = ("#3e8a3a", "#5aa84a") if not dark else ("#1e4a24", "#2a5a2e")
    o = (f'<path d="M{F(x)} {F(y)}q{F(-10 * s)} {F(-18 * s)} {F(-4 * s)} {F(-38 * s)}q{F(8 * s)} {F(18 * s)} {F(4 * s)} {F(38 * s)}z" fill="{g1}"/>'
        f'<path d="M{F(x)} {F(y)}q{F(-6 * s)} {F(-18 * s)} {F(-4 * s)} {F(-36 * s)}" stroke="{g2}" stroke-width="{F(.6 * s)}" fill="none"/><path '
         f'd="M{F(x + 2 * s)} {F(y)}q{F(12 * s)} {F(-16 * s)} {F(8 * s)} {F(-34 * s)}q{F(-8 * s)} {F(16 * s)} {F(-8 * s)} {F(34 * s)}z" fill="{g2}"/>'
         f'<path d="M{F(x + 1 * s)} {F(y)}q{F(2 * s)} {F(-22 * s)} {F(12 * s)} {F(-30 * s)}" stroke="#4a8a3a" stroke-width="{F(.9 * s)}" fill="none"/>')
    for k in range(7):
        t = (k + 1) / 8
        bx, by = x + 1 * s + 12 * s * t * 1.05, y - 30 * s * (t ** .6) + 4 * s * t * t
        r = (3.4 - k * .3) * s
        o += (f'<path d="M{F(bx)} {F(by - 2 * s)}v{F(2 * s)}" stroke="#4a8a3a" stroke-width="{F(.5 * s)}"/><path d="M{F(bx - r)} {F(by + r * .9)}q{F(0)} {F(-r * 1.9)} {F(r)} {F(-r * 1.9)}t{F(r)} {F(r * 1.9)}l{F(-r * .5)} '
              f'{F(-r * .3)}l{F(-r * .5)} {F(r * .3)}l{F(-r * .5)} {F(-r * .3)}z" fill="#fbfbf6"/><path d="M{F(bx + r * .2)} '
              f'{F(by - r * .8)}q{F(r * .7)} {F(.3 * r)} {F(r * .7)} {F(r * 1.6)}" stroke="#d8dcd0" stroke-width="{F(.5 * s)}" fill="none"/>')
    return o


def may_day(dark):
    defs = day_sky(dark, "#9ccaf0", "#d4eaf8", "#f6f4e6") + common_defs(dark, "#3a5a3a")
    o = sky()
    if dark:
        o += stars(60, 81, "#fff", 200) + '<path d="M140 80a16 16 0 1 0 14 22a12 12 0 1 1-14-22z" fill="#f4f0dc" opacity=".9"/>'
    else:
        o += cloud(220, 70, .9, "#ffffff", .92, 20, 90) + cloud(560, 50, .7, "#ffffff", .88, -16, 80)
    o += ridge(250, 14, 8, 91, "#a8c8a0" if not dark else "#1a2a30", op=.9)
    o += SC.grove(lambda x: 262 + 6 * math.sin(x / 70), -360, 720, dark, "#d4eaf8" if not dark else "#1a2450", 92)
    o += meadow(dark, 300, seed=93)
    o += leafy(560, 360, 230, dark, 94)
    # a little stall of muguet pots on a wooden crate, bunches tied with ribbon
    wood = nightc("#a8784a", dark)
    o += f'<rect x="590" y="372" width="110" height="46" fill="{wood}"/>' + "".join(f'<path d="M590 {380 + k * 12}h110" stroke="{blend(wood, "#000000", .3)}" stroke-width="1.4"/>' for k in range(4))
    o += f'<rect x="590" y="372" width="110" height="6" fill="{blend(wood, "#ffffff", .2)}"/>'
    for k in range(4):
        px = 604 + k * 26
        o += f'<path d="M{px - 9} 372l2-14h14l2 14z" fill="{nightc("#b8643a", dark)}"/><rect x="{px - 10}" y="356" width="20" height="4" fill="{nightc("#c8744a", dark)}"/>'
        o += muguet(px - 2, 358, .55, dark) + muguet(px + 3, 358, .45, dark)
    o += shadow(645, 418, 110, 80, dark)
    # clumps of muguet in the grass
    r = random.Random(95)
    for _ in range(12):
        x, y = r.uniform(-340, 720), r.uniform(404, 478)
        if 420 < x < 720 and y < 440:
            continue
        o += muguet(x, y, r.uniform(1.1, 1.6), dark)
    # a girl offers a bunch of muguet wrapped in paper with a ribbon
    bunch = lambda hr, hl, u: (f'<path d="M{F(hr[0] - 4 * u)} {F(hr[1] - 6 * u)}l{F(4 * u)} {F(10 * u)} {F(4 * u)} {F(-10 * u)}z" fill="#f4efe2"/>'  # noqa: E731
                               + "".join(muguet(hr[0] + dx * u, hr[1] - 5 * u, .32 * u, dark) for dx in (-2, 0, 2))
                               + f'<path d="M{F(hr[0] - 2 * u)} {F(hr[1])}h{F(4 * u)}" stroke="#d83a5a" stroke-width="{F(1 * u)}"/>')
    o += figure(500, 462, 128, "#f2f0ea", "#6a8ac8", SKINS[0], HAIRS[4], kind="child", pose=("out", "down"), dress=-20, hair_style="braids", hat="wreath", dark=dark, hold=bunch)
    o += figure(430, 450, 200, "#7a9a5a", "#3a3a4a", SKINS[2], HAIRS[1], pose=("hip", "down"), hair_style="ponytail", dark=dark)
    for k, c in enumerate(("#f6f2e6", "#f2c84a", "#a8c8f0")):
        o += butterfly(380 + k * 110, 300 + k * 30, c if not dark else blend(c, "#141a40", .4), 9 + k * 2, k * 3)
    return svg(o, defs)


def rose_bush(x, y, w, c, dark, seed):
    r = random.Random(seed)
    g = ["#2e5a2a", "#3e7a36", "#5a9a46"] if not dark else ["#142a18", "#1c3420", "#24402a"]
    o = "".join(f'<circle cx="{F(x + r.uniform(-w, w))}" cy="{F(y - r.uniform(0, w * .8))}" r="{F(r.uniform(5, 9))}" fill="{g[k % 3]}"/>' for k in range(int(w * 1.4)))
    cc = nightc(c, dark)
    for _ in range(int(w / 3)):
        fx, fy = x + r.uniform(-w * .9, w * .9), y - r.uniform(4, w * .8)
        o += (f'<circle cx="{F(fx)}" cy="{F(fy)}" r="3.6" fill="{blend(cc, "#000000", .2)}"/><circle cx="{F(fx - .6)}" cy="{F(fy - .6)}" '
              f'r="2.6" fill="{cc}"/><path d="M{F(fx - 1.4)} {F(fy - .4)}q1.4-1.6 2.8 0" stroke="{blend(cc, "#000000", .3)}" stroke-width=".5" fill="none"/>')
    return o


def bouquet(x, y, s, dark):
    o = f'<path d="M{F(x - 7 * s)} {F(y - 8 * s)}l{F(7 * s)} {F(16 * s)} {F(7 * s)} {F(-16 * s)}z" fill="#f2e6ea"/><path d="M{F(x)} {F(y + 8 * s)}l{F(7 * s)} {F(-16 * s)}h{F(-3 * s)}z" fill="#000" opacity=".1"/>'
    for (dx, dy, c) in ((-5, -10, "#e8507a"), (0, -14, "#f2a6c0"), (5, -10, "#f2d24a"), (-2, -6, "#d8304a"), (3, -6, "#ffffff")):
        cx, cy = x + dx * s, y + dy * s
        o += f'<circle cx="{F(cx)}" cy="{F(cy)}" r="{F(3.4 * s)}" fill="{nightc(c, dark, .2)}"/><circle cx="{F(cx - .8 * s)}" cy="{F(cy - .8 * s)}" r="{F(1.4 * s)}" fill="#fff" opacity=".3"/>'
    o += f'<path d="M{F(x - 3 * s)} {F(y + 1 * s)}h{F(6 * s)}" stroke="#d83a5a" stroke-width="{F(1.4 * s)}"/>'
    return o


def picket_fence(x0, x1, y, dark):
    c = "#f4f2ec" if not dark else "#8a8ea0"
    o = f'<path d="M{x0} {y - 24}H{x1}M{x0} {y - 10}H{x1}" stroke="{blend(c, "#000000", .15)}" stroke-width="3"/>'
    o += "".join(f'<path d="M{x} {y}v-34l4-5 4 5v34z" fill="{c}"/><path d="M{x + 6} {y}v-34l2 0v34z" fill="#000" opacity=".1"/>' for x in range(x0, x1, 14))
    return o


def mothers_day(dark):
    defs = day_sky(dark, "#a8d0f0", "#e0eef8", "#fbf0ea") + common_defs(dark, "#3a5a3a")
    o = sky()
    if dark:
        o += stars(50, 61, "#fff", 200)
    else:
        o += cloud(160, 70, .8, "#ffffff", .9, 20, 90) + cloud(500, 50, .6, "#ffffff", .85, -12, 80)
    o += ridge(246, 12, 8, 71, "#b0cca8" if not dark else "#1a2a30", op=.9)
    o += SC.grove(lambda x: 262 + 5 * math.sin(x / 60), -360, 720, dark, "#e0eef8" if not dark else "#1a2450", 72)
    o += meadow(dark, 300, ("#86c064", "#6aa64e"), seed=73)
    # the house with a climbing rose, the picket fence, the rose bushes
    wall = nightc("#f2e6d4", dark)
    o += f'<rect x="580" y="150" width="160" height="200" fill="{wall}"/><path d="M570 154l90-60 90 60z" fill="{nightc("#a8523a", dark)}"/>'
    o += FE.window(604, 200, 40, 54, "#fbfaf6", "#9ab8d0", dark, curtain="#e8a0b0") + FE.window(668, 200, 40, 54, "#fbfaf6", "#9ab8d0", dark)
    o += f'<rect x="640" y="286" width="40" height="64" fill="{nightc("#4a7a8a", dark)}"/><circle cx="672" cy="320" r="2" fill="#e2b84a"/>'
    o += rose_bush(596, 300, 14, "#e8507a", dark, 74) + rose_bush(708, 290, 12, "#f2a6c0", dark, 75)
    o += picket_fence(-360, 580, 352, dark)
    o += rose_bush(80, 350, 30, "#e8507a", dark, 76) + rose_bush(-160, 350, 26, "#f2d24a", dark, 77) + rose_bush(300, 350, 30, "#f2a6c0", dark, 78)
    # a garden table set for breakfast, a heart garland between the tree and the house
    o += leafy(470, 330, 190, dark, 79)
    o += cord(400, 190, 590, 200, 14, "#c8a080")
    for i, (x, y, _t) in enumerate(curve_pts(400, 190, 590, 200, 14, 8)):
        o += motion(f'<g>{sway(x, y, 7, 3.6 + i % 3 * .4, i * .3)}<path d="M{F(x)} {F(y)}v5" stroke="#c8a080" stroke-width=".7"/><path '
            f'd="{SC.heart(x, y + 13, 7)}" fill="{nightc("#e8507a", dark)}"/><path d="{SC.heart(x - 1.6, y + 11, 2.4)}" fill="#fff" opacity=".3"/></g>')
    # the child gives a bouquet and a card to their mother
    gift = lambda hr, hl, u: bouquet(hr[0], hr[1] - 2 * u, 1.3 * u, dark) + (  # noqa: E731
        f'<g transform="rotate(-8 {F(hl[0])} {F(hl[1])})"><rect x="{F(hl[0] - 5 * u)}" y="{F(hl[1] - 7 * u)}" width="{F(10 * u)}" height="{F(7 * u)}" fill="#fbf6ee"/>'
        f'<path d="{SC.heart(hl[0], hl[1] - 3.4 * u, 2.4 * u)}" fill="#e8507a"/></g>')
    o += figure(540, 462, 126, "#f2c84a", "#3a5a8a", SKINS[1], HAIRS[2], kind="child", pose=("raise", "forward"), hair_style="short", dark=dark, hold=gift)
    o += figure(640, 452, 200, "#d86a8a", "#3a3a4a", SKINS[1], HAIRS[1], pose=("chest", "down"), dress=-14, hair_style="long", dark=dark)
    return svg(o, defs)


def fathers_day(dark):
    defs = day_sky(dark, "#f2b47a", "#f8d6a8", "#fbeacc", "#0a1030", "#1e2a58", "#4a3a6a")
    defs += lin("lake", [(0, "#c8a07a"), (.4, "#7a9ab0"), (1, "#4a6a88")] if not dark else [(0, "#2a2a50"), (1, "#0a1028")])
    defs += common_defs(dark, "#2a3a4a") + FE.FLAMES.replace("<!--m-->", "").replace("<!--/m-->", "")[:0]
    o = sky() + FLAMES
    if dark:
        o += stars(80, 51, "#fff", 200) + '<path d="M520 90a16 16 0 1 0 14 22a12 12 0 1 1-14-22z" fill="#f4f0dc" opacity=".95"/>'
    else:
        o += ('<path d="M-360 230H720" stroke="#fff6d0" stroke-width="0"/>'
              + cloud(120, 60, .9, "#fff2e0", .9, 20, 90) + cloud(430, 40, .7, "#fff2e0", .85, -14, 80))
        o += '<path d="M470 236a26 26 0 0 1 52 0z" fill="#ffe8a8"/>'
    o += ridge(222, 16, 8, 61, "#8a9a90" if not dark else "#141c38", op=.95)
    parts = {}
    for k in range(48):
        conifer(-350 + k * 23 + (k * 7) % 9, 248, 26 + (k * 11) % 18, "#3e5a46" if not dark else "#0e1a26", None, random.Random(k), parts)
    o += "".join(f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in parts.items())
    o += '<rect x="-360" y="246" width="1080" height="234" fill="url(#lake)"/>'
    o += f'<path d="M-360 246H720" stroke="{"#fff2d0" if not dark else "#3a3a6a"}" stroke-width="1" opacity=".6"/>'
    # reflections of the forest, sun glitter (or the moon's path)
    o += "".join(f'<path d="M{-350 + k * 23} 250v{14 + (k * 11) % 12}" stroke="{"#4a6a5a" if not dark else "#0e1a2e"}" stroke-width="7" opacity=".35"/>' for k in range(48))
    r = random.Random(8)
    gl = "#fff2c0" if not dark else "#e8e6d0"
    o += "".join(f'<path d="M{F(496 + r.uniform(-30, 30) * (1 + k / 20))} {F(254 + k * 4)}h{F(r.uniform(6, 18))}" stroke="{gl}" stroke-width="1.4" opacity=".7"/>' for k in range(40))
    o += "".join(f'<path d="M{F(r.uniform(-360, 720))} {F(r.uniform(262, 470))}h{F(r.uniform(10, 34))}" stroke="#fff" stroke-width=".8" opacity="{.25 if not dark else .1}"/>' for _ in range(70))
    # a fish jumps, rings spread
    o += motion('<g transform="translate(360 300)"><g opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.05;.3;.35;1" dur="5s" repeatCount="indefinite"/><animateTransform '
        'attributeName="transform" type="translate" values="0 10;14 -22;28 10;28 10" keyTimes="0;.17;.33;1" dur="5s" repeatCount="indefinite"/><path d="M-7 0q7-6 14 0q-7 6-14 0zM7 0l5-4v8z" fill="#8a9aa8"/></g>'
                '<ellipse cx="28" cy="12" rx="2" ry=".6" fill="none" stroke="#fff" stroke-width=".8" opacity="0"><animate attributeName="rx" values="2;2;24" keyTimes="0;.33;1" dur="5s" repeatCount="indefinite"/><animate '
                'attributeName="ry" values=".6;.6;5" keyTimes="0;.33;1" dur="5s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0;.7;0" keyTimes="0;.32;.4;1" dur="5s" repeatCount="indefinite"/></ellipse></g>')
    # reeds on the left bank, a rowing boat
    o += "".join(f'<path d="M{x} 476q{(x % 7) - 3} -30 {(x % 11) - 5} -{50 + x % 30}" stroke="{"#5a6a2a" if not dark else "#14200e"}" stroke-width="1.6" fill="none"/>' for x in range(-360, 300, 9))
    o += "".join(f'<rect x="{x + (x % 11) - 7}" y="{420 - x % 30}" width="3" height="10" rx="1.5" fill="{"#6a4a2a" if not dark else "#1a120c"}"/>' for x in range(-350, 300, 27))
    o += f'<path d="M150 300h60l-8 8h-44z" fill="{nightc("#8a5a3a", dark)}"/><path d="M152 300h56" stroke="{nightc("#c8a06a", dark)}" stroke-width="1.6"/><path d="M150 310q30 4 60-2" stroke="#fff" stroke-width=".8" opacity=".3" fill="none"/>'
    # the wooden jetty
    deck = nightc("#9a7048", dark)
    o += f'<path d="M420 386L720 360V400L420 420z" fill="{deck}"/>' + "".join(f'<path d="M{420 + k * 25} {386 - k * 2.1:.0f}v{34 - k * .9:.0f}" stroke="{blend(deck, "#000000", .3)}" stroke-width="1"/>' for k in range(12))
    o += f'<path d="M420 386L720 360" stroke="{blend(deck, "#ffffff", .25)}" stroke-width="1.4"/>' + "".join(f'<path d="M{x} {420 - (x - 420) * .066:.0f}v26" stroke="{blend(deck, "#000000", .35)}" stroke-width="5"/>' for x in (430, 560, 690))
    o += '<path d="M420 420L720 400V404L420 424z" fill="#000" opacity=".2"/>'
    # father casting a line, child with a landing net and a bucket; a lantern on the jetty
    rod = lambda hr, hl, u: (f'<path d="M{F(hr[0])} {F(hr[1])}L{F(hr[0] - 70)} {F(hr[1] - 90)}" stroke="#3a2a1a" stroke-width="1.6"/>'  # noqa: E731
                             f'<path d="M{F(hr[0] - 70)} {F(hr[1] - 90)}Q{F(hr[0] - 130)} {F(hr[1] - 40)} 330 330" stroke="#e8e8e8" stroke-width=".5" fill="none" opacity=".8"/>'
                             f'<circle cx="{F(hr[0] - 2)}" cy="{F(hr[1] + 4)}" r="3" fill="#2a2a2a"/>'
                             '<path d="M330 330v-4" stroke="#d83a3a" stroke-width="2"/><circle cx="330" cy="331" r="1.6" fill="#fff"/>')
    o += figure(540, 394, 196, "#4a6a8a", "#5a5040", SKINS[1], HAIRS[2], pose=((-2, -76), (-4, -70)), hat="straw", beard="#4a3424", dark=dark, cast=False, hold=rod)
    net = lambda hr, hl, u: (f'<path d="M{F(hr[0])} {F(hr[1])}l{F(16 * u)} {F(-22 * u)}" stroke="#7a5a3a" stroke-width="{F(1 * u)}"/>'  # noqa: E731
                             f'<ellipse cx="{F(hr[0] + 19 * u)}" cy="{F(hr[1] - 26 * u)}" rx="{F(5 * u)}" ry="{F(4 * u)}" fill="none" stroke="#3a3a3a" stroke-width="{F(.7 * u)}"/>'
                             f'<path d="M{F(hr[0] + 14 * u)} {F(hr[1] - 26 * u)}q{F(5 * u)} {F(10 * u)} {F(10 * u)} 0" stroke="#5a5a5a" stroke-width="{F(.4 * u)}" fill="#fff" fill-opacity=".15"/>')
    o += figure(636, 384, 120, "#e8642a", "#3a4a6a", SKINS[1], HAIRS[3], kind="child", pose=("hip", "down"), hat="cap", dark=dark, cast=False, hold=net)
    o += f'<path d="M676 380l-3-16h16l-3 16z" fill="{nightc("#7a8a9a", dark)}"/><path d="M673 364q8-8 16 0" stroke="#5a5a5a" stroke-width="1" fill="none"/>'
    o += (f'<rect x="460" y="372" width="12" height="16" fill="{"#2a2a2a"}"/><rect x="462" y="375" width="8" height="10" '
          f'fill="{"#ffd98a" if dark else "#d8e0e8"}"/><path d="M466 372v-4M462 368h8" stroke="#2a2a2a" stroke-width="1.4"/>' + (flame(466, 384, .5, 1) if dark else ""))
    return svg(o, defs)


def backpack(x, y, s, c):
    return (f'<rect x="{F(x - 7 * s)}" y="{F(y - 10 * s)}" width="{F(14 * s)}" height="{F(17 * s)}" rx="{F(3 * s)}" fill="{c}"/><rect x="{F(x - 5 * s)}" y="{F(y - 1 * s)}" width="{F(10 * s)}" '
        f'height="{F(6 * s)}" rx="{F(1.6 * s)}" fill="{blend(c, "#000000", .2)}"/><path d="M{F(x - 7 * s)} {F(y - 6 * s)}h{F(14 * s)}" stroke="{blend(c, "#ffffff", .3)}" stroke-width="{F(.6 * s)}"/>')


def back_to_school(dark):
    defs = day_sky(dark, "#88bce8", "#c4dff4", "#eef4f0") + common_defs(dark, "#4a5a6a")
    o = sky()
    if dark:
        o += stars(40, 41, "#fff", 160)
    else:
        o += cloud(180, 60, .9, "#ffffff", .9, 20, 90) + cloud(470, 40, .7, "#ffffff", .85, -14, 80)
    o += ridge(250, 10, 8, 41, "#b0c8b8" if not dark else "#1a2440", op=.9)
    # the school: dressed stone, slate roof, a clock, tall windows, a playground wall and gate
    stone = nightc("#e8dcc4", dark)
    slate = nightc("#5a6070", dark)
    o += f'<rect x="250" y="160" width="470" height="200" fill="{stone}"/><rect x="250" y="160" width="470" height="200" fill="url(#roomlight)"/>'
    o += "".join(f'<path d="M250 {160 + k * 10}H720" stroke="{blend(stone, "#000000", .1)}" stroke-width=".6"/>' for k in range(20))
    o += f'<path d="M240 162l20-40h450l20 40z" fill="{slate}"/>' + "".join(f'<path d="M{260 + k * 30} 122l-6 40" stroke="#000" stroke-width=".5" opacity=".25"/>' for k in range(16))
    o += f'<path d="M430 122l55-46 55 46z" fill="{slate}"/><rect x="440" y="122" width="90" height="40" fill="{stone}"/>'
    o += '<circle cx="485" cy="140" r="14" fill="#fbfaf6" stroke="#2a2a2a" stroke-width="2"/><path d="M485 140v-9M485 140l6 3" stroke="#2a2a2a" stroke-width="1.6" stroke-linecap="round"/>'
    o += (f'<path d="M485 76v-20" stroke="#4a4a4a" stroke-width="2"/><path d="M485 58h18v12h-18z" fill="{nightc("#2a4a9a", dark)}"/>'
          f'<path d="M491 58v12" stroke="#fff" stroke-width="6"/><path d="M497 58v12" stroke="{nightc("#d82a2a", dark)}" stroke-width="6"/>')
    for f_ in range(2):
        for c in range(7):
            if c == 3 and f_ == 1:
                continue
            o += FE.window(268 + c * 64, 186 + f_ * 84, 34, 56, "#f4f2ec", "#9ab8d0", dark and (c + f_) % 2 == 0, arch=f_ == 0, seed=c)
    o += f'<path d="M458 360v-50q27-22 54 0v50z" fill="{nightc("#3a5a7a", dark)}"/><path d="M485 316v44" stroke="#000" stroke-width="1" opacity=".3"/>'
    o += f'<rect x="-360" y="340" width="610" height="30" fill="{nightc("#d8ccb4", dark)}"/><rect x="-360" y="336" width="610" height="5" fill="{nightc("#c4b498", dark)}"/>'
    o += f'<path d="M-360 370H720V480H-360z" fill="{big(nightc("#c8beb0", dark))}"/>'
    o += "".join(f'<path d="M{x} 380l-{12 + (x % 5)} 100" stroke="{nightc("#b8ae9e", dark)}" stroke-width="1"/>' for x in range(-340, 720, 60))
    # hopscotch chalked on the ground
    ch = "#fbfaf6" if not dark else "#c8ccd8"
    o += "".join(f'<rect x="{-60 + c * 26}" y="{450 - k * 18}" width="26" height="18" fill="none" stroke="{ch}" stroke-width="1.2" transform="skewX(-20)"/>' for k, c in ((0, 0), (1, 0), (2, -.5), (2, .5), (3, 0)))
    # plane trees with a few yellow leaves
    o += leafy(170, 372, 240, dark, 42, tones=[("#4a6a2a", "#6a8a3a", "#9ab45a"), ("#6a7a2a", "#9aa03a", "#d0c25a")] if not dark else None)
    leaf = '<path d="M0-4q4 2 0 8q-4-6 0-8z" fill="#d8b03a"/>'
    o += "".join(falling(leaf, 100 + k * 40, 30, 9 + k % 3, k * 2.3) for k in range(6))
    # a parent walks a child in, two pupils with satchels
    o += figure(560, 452, 198, "#7a8a9a", "#2a2a3a", SKINS[0], HAIRS[1], pose=("down", (2, -46)), coat=-40, hair_style="short", beard="#3a2a1e", dark=dark)
    o += figure(610, 462, 120, "#e8a82a", "#2a4a7a", SKINS[0], HAIRS[4], kind="child", pose=((-8, -44), "down"), hair_style="ponytail", dark=dark,
                hold_back=lambda hr, hl, u: backpack(610 - 1 * u, 462 - 60 * u, 1.3 * u, nightc("#d83a5a", dark)))
    o += figure(680, 456, 116, "#3a8a5a", "#3a3a4a", SKINS[4], HAIRS[0], kind="child", pose=("wave", "down"), hair_style="curly", dark=dark,
                hold_back=lambda hr, hl, u: backpack(680, 456 - 60 * u, 1.3 * u, nightc("#2a6ac8", dark)))
    o += figure(470, 468, 124, "#c84a3a", "#2a2a3a", SKINS[3], HAIRS[0], kind="child", pose=("down", "down"), hair_style="short", dark=dark,
                hold=lambda hr, hl, u: f'<rect x="{F(hr[0] - 1 * u)}" y="{F(hr[1] - 1 * u)}" width="{F(14 * u)}" height="{F(10 * u)}" rx="{F(1.4 * u)}" fill="{nightc("#7a4a2a", dark)}"/><path '
                    f'd="M{F(hr[0])} {F(hr[1])}h{F(4 * u)}" stroke="#3a2a1a" stroke-width="{F(1 * u)}"/><path d="M{F(hr[0] + 4 * u)} {F(hr[1] + 3 * u)}h{F(6 * u)}" stroke="#e2b84a" stroke-width="{F(.8 * u)}"/>')
    defs += room_defs(dark, "#000", "#000")
    return svg(o, defs)


# ---------------------------------------------------------------------------------- town & crowds
def facade(x, base, w, h, wall, roof, dark, seed, shutters=None, balcony=False, floors=None):
    """A town house front: rendered wall with a shaded edge, tiled roof, rows of shuttered
    windows (lit at random at night), a door, an optional wrought-iron balcony."""
    r = random.Random(seed)
    wall, roof = nightc(wall, dark), nightc(roof, dark)
    o = f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{wall}"/><rect x="{x + w - 5}" y="{base - h}" width="5" height="{h}" fill="#000" opacity=".12"/>'
    o += f'<path d="M{x - 4} {base - h}h{w + 8}l-6-10h{-w + 4}z" fill="{roof}"/><path d="M{x - 4} {base - h}h{w + 8}" stroke="#000" stroke-width="1.4" opacity=".2"/>'
    n = floors or max(2, int((h - 34) / 40))
    cols = max(2, int(w / 30))
    gap = w / cols
    for f_ in range(n):
        for c in range(cols):
            wx, wy = x + c * gap + gap / 2 - 7, base - h + 14 + f_ * 40
            o += FE.window(wx, wy, 14, 24, "#f4f2ec", "#7a9ab8", dark and r.random() < .6, seed=seed + f_ * 7 + c)
            if shutters:
                sc = nightc(shutters, dark)
                o += f'<rect x="{F(wx - 7)}" y="{wy}" width="6" height="24" fill="{sc}"/><rect x="{F(wx + 15)}" y="{wy}" width="6" height="24" fill="{sc}"/>'
                o += f'<path d="M{F(wx - 7)} {wy + 6}h6M{F(wx - 7)} {wy + 12}h6M{F(wx - 7)} {wy + 18}h6M{F(wx + 15)} {wy + 6}h6M{F(wx + 15)} {wy + 12}h6M{F(wx + 15)} {wy + 18}h6" stroke="#000" stroke-width=".6" opacity=".25"/>'
        if balcony and f_ == 0:
            o += f'<path d="M{x + 4} {base - h + 40}h{w - 8}" stroke="#2a2a30" stroke-width="2"/>' + "".join(f'<path d="M{x + 6 + k * 5} {base - h + 40}v-9" stroke="#2a2a30" stroke-width=".8"/>' for k in range(int((w - 10) / 5)))
    o += f'<rect x="{F(x + w / 2 - 8)}" y="{base - 26}" width="16" height="26" fill="{blend(wall, "#000000", .45)}"/><path d="M{F(x + w / 2 - 10)} {base - 27}h20" stroke="{blend(wall, "#ffffff", .3)}" stroke-width="2"/>'
    return o


def confetti(n, seed, cols, x0=-300, x1=720):
    r = random.Random(seed)
    out = ""
    for k in range(n):
        c = cols[k % len(cols)]
        shape = f'<rect x="-2" y="-1" width="4" height="2.4" fill="{c}"/>' if k % 3 else f'<circle r="1.6" fill="{c}"/>'
        out += falling(shape, r.uniform(x0, x1), r.uniform(-60, 60), r.uniform(7, 13), r.uniform(0, 13), True)
    return out


def carnival_king(x, base, s, dark):
    """The carnival king, a giant papier-mâché head on the float: a jolly face, rosy cheeks, a
    curled moustache, a gold crown with jewels, a ruff collar."""
    skin = nightc("#f4c8a0", dark, .2)
    o = (f'<path d="M{F(x - 40 * s)} {F(base)}q{F(40 * s)} {F(-30 * s)} {F(80 * s)} 0z" fill="{nightc("#f6f2ea", dark)}"/>'
         + "".join(f'<path d="M{F(x - 40 * s + k * 10 * s)} {F(base - (abs(k - 4) * -1 + 4) * 3 * s)}q{F(5 * s)} {F(-6 * s)} {F(10 * s)} 0" stroke="#c8c0b4" stroke-width="{F(1 * s)}" fill="none"/>' for k in range(8))
         + f'<ellipse cx="{F(x)}" cy="{F(base - 46 * s)}" rx="{F(34 * s)}" ry="{F(40 * s)}" fill="url(#kingface)"/><ellipse cx="{F(x - 34 * s)}" '
             f'cy="{F(base - 44 * s)}" rx="{F(6 * s)}" ry="{F(10 * s)}" fill="{skin}"/><ellipse cx="{F(x + 34 * s)}" cy="{F(base - 44 * s)}" rx="{F(6 * s)}" '
             f'ry="{F(10 * s)}" fill="{blend(skin, "#000000", .1)}"/><ellipse cx="{F(x - 18 * s)}" cy="{F(base - 36 * s)}" rx="{F(8 * s)}" ry="{F(5 * s)}" '
             f'fill="#e8605a" opacity=".5"/><ellipse cx="{F(x + 18 * s)}" cy="{F(base - 36 * s)}" rx="{F(8 * s)}" ry="{F(5 * s)}" fill="#e8605a" opacity=".5"/>')
    for ex in (-12, 12):
        o += (f'<ellipse cx="{F(x + ex * s)}" cy="{F(base - 54 * s)}" rx="{F(6 * s)}" ry="{F(7 * s)}" fill="#fff"/><circle cx="{F(x + ex * s + 1 * s)}" '
            f'cy="{F(base - 53 * s)}" r="{F(3.4 * s)}" fill="#3a6aa8"/><circle cx="{F(x + ex * s + 1 * s)}" cy="{F(base - 53 * s)}" r="{F(1.6 * s)}" '
              f'fill="#1a1410"/><circle cx="{F(x + ex * s)}" cy="{F(base - 55 * s)}" r="{F(1 * s)}" fill="#fff"/><path d="M{F(x + ex * s - 7 * s)} '
              f'{F(base - 63 * s)}q{F(7 * s)} {F(-5 * s)} {F(14 * s)} 0" stroke="#5a3a1a" stroke-width="{F(2.4 * s)}" fill="none" stroke-linecap="round"/>')
    o += f'<ellipse cx="{F(x)}" cy="{F(base - 42 * s)}" rx="{F(7 * s)}" ry="{F(8 * s)}" fill="{blend(skin, "#e06a5a", .35)}"/><ellipse cx="{F(x - 2 * s)}" cy="{F(base - 45 * s)}" rx="{F(2.4 * s)}" ry="{F(2 * s)}" fill="#fff" opacity=".5"/>'
    o += (f'<path d="M{F(x - 16 * s)} {F(base - 26 * s)}q{F(16 * s)} {F(16 * s)} {F(32 * s)} 0q{F(-16 * s)} {F(6 * s)} {F(-32 * s)} 0z" fill="#8a2a2a"/>'
          f'<path d="M{F(x - 10 * s)} {F(base - 22 * s)}q{F(10 * s)} {F(4 * s)} {F(20 * s)} 0" stroke="#fff" stroke-width="{F(2.4 * s)}" fill="none"/>')
    o += (f'<path d="M{F(x)} {F(base - 32 * s)}q{F(-10 * s)} {F(-6 * s)} {F(-20 * s)} {F(2 * s)}q{F(-4 * s)} {F(-6 * s)} {F(2 * s)} {F(-6 * s)}q{F(10 * s)} {F(-2 * s)} '
          f'{F(18 * s)} {F(4 * s)}q{F(8 * s)} {F(-6 * s)} {F(18 * s)} {F(-4 * s)}q{F(6 * s)} 0 {F(2 * s)} {F(6 * s)}q{F(-10 * s)} {F(-8 * s)} {F(-20 * s)} {F(-2 * s)}z" fill="#5a3a1a"/>')
    pts = "".join(f"l{F(7 * s)} {F(-18 * s)}l{F(7 * s)} {F(18 * s)}" for _ in range(4))
    o += f'<path d="M{F(x - 30 * s)} {F(base - 76 * s)}l{F(2 * s)} {F(-6 * s)}{pts}l{F(2 * s)} {F(6 * s)}z" fill="url(#goldh)"/>'
    o += "".join(f'<circle cx="{F(x - 20 * s + k * 13 * s)}" cy="{F(base - 80 * s)}" r="{F(3 * s)}" fill="{c}"/>' for k, c in enumerate(("#c8202a", "#2a7ac8", "#2a9a4a", "#c8202a")))
    return o


def carnival(dark):
    defs = day_sky(dark, "#78b8ec", "#bcdcf4", "#f4eee0") + common_defs(dark, "#4a4a5a")
    defs += SC.rad("kingface", [(0, "#fbd8b4", 1), (.7, "#f0b888", 1), (1, "#d8946a", 1)])
    cols = ["#e8437a", "#f2b12a", "#3d8ee8", "#45b35a", "#8b5fd6", "#f07a3a"]
    o = sky()
    if dark:
        o += stars(50, 31, "#fff", 160)
    else:
        o += cloud(200, 70, .9, "#ffffff", .9, 20, 90)
    walls = ["#f2c8a0", "#f6e2a8", "#e8a890", "#f4d8c0", "#d8c8a0", "#f0b8a0"]
    for k in range(13):
        x = -360 + k * 84
        o += facade(x, 360, 80, 170 + (k * 37) % 60, walls[k % 6], "#a8523a", dark, k + 3, shutters=["#3a7a6a", "#4a6a9a", "#7a8a3a"][k % 3], balcony=k % 2 == 0)
    o += f'<rect x="-360" y="360" width="1080" height="120" fill="{big(nightc("#b8aa98", dark))}"/>'
    o += FE.cobbles(368, 480, -360, 720, nightc("#b8aa98", dark), nightc("#9a8c78", dark), 32)
    o += bunting(-360, 140, 720, 150, 24, 40, cols, "#5a5a5a", 12, 5, "tri")
    # the float: a decorated platform on wheels, flowers along its skirt, the king on top
    o += f'<path d="M440 400h280v-40h-280z" fill="{nightc("#3a7ac8", dark)}"/><path d="M440 360h280v6h-280z" fill="{nightc("#2a5a9a", dark)}"/>'
    r = random.Random(33)
    o += "".join(f'<circle cx="{F(440 + k * 7)}" cy="{F(400 + r.uniform(-2, 2))}" r="5" fill="{nightc(cols[k % 6], dark, .2)}"/><circle cx="{F(440 + k * 7)}" cy="{F(400)}" r="1.6" fill="#fff6c0"/>' for k in range(41))
    o += "".join(f'<circle cx="{wx}" cy="414" r="12" fill="#2a2a2a"/><circle cx="{wx}" cy="414" r="5" fill="#8a8a8a"/>' for wx in (480, 680))
    o += carnival_king(590, 360, 1.5, dark)
    for k in range(5):
        x0 = 450 + k * 56
        o += f'<path d="M{x0} 360q{8} {20} {-4} {40}q{-6} {12} {4} {24}" stroke="{cols[k]}" stroke-width="1.4" fill="none"/>'
    # costumed children: a harlequin, a child with a butterfly mask, a parent with a horn
    harl = lambda hr, hl, u: f'<path d="M{F(hr[0])} {F(hr[1])}q{F(10 * u)} {F(-14 * u)} {F(22 * u)} {F(-2 * u)}q{F(-8 * u)} {F(14 * u)} {F(-22 * u)} {F(2 * u)}" stroke="#f2b12a" stroke-width="{F(.8 * u)}" fill="none"/>'  # noqa: E731
    o += figure(380, 466, 124, "#d83a5a", "#2a3a7a", SKINS[0], HAIRS[3], kind="child", pose=("up", "down"), hat="party", hair_style="short", dark=dark, hold=harl)
    o += figure(430, 470, 120, "#45b35a", "#f2b12a", SKINS[2], HAIRS[1], kind="child", pose=("wave", "hip"), dress=-18, hair_style="curly", dark=dark)
    mask = '<path d="M-9-1q4-5 9 0q5-5 9 0q-1 5-5 4l-4-2-4 2q-4 1-5-4z" fill="#8b5fd6"/><circle cx="-4" cy="-.4" r="1.6" fill="#1a1410"/><circle cx="4" cy="-.4" r="1.6" fill="#1a1410"/>'
    o += f'<g transform="translate(430 {470 - 85 * 1.2 + .4 * 1.2}) scale(1.1)">{mask}</g>'
    o += figure(330, 460, 196, "#f2b12a", "#3a3a4a", SKINS[4], HAIRS[0], pose=("raise", "down"), hair_style="short", hat="party", dark=dark,
                hold=lambda hr, hl, u: f'<path d="M{F(hr[0])} {F(hr[1])}l{F(-8 * u)} {F(-2 * u)}l{F(-4 * u)} {F(-3 * u)}v{F(6 * u)}z" fill="#3d8ee8"/>')
    o += confetti(60, 34, cols)
    return svg(o, defs)


def guitar(x, y, s, c="#b8642a"):
    return (f'<g transform="rotate(-28 {F(x)} {F(y)})"><path d="M{F(x - 10 * s)} {F(y)}q{F(-3 * s)} {F(-7 * s)} {F(3 * s)} {F(-8 * s)}q{F(4 * s)} 0 {F(6 * s)} {F(-2 * s)}q{F(6 * s)} {F(-2 * s)} {F(8 * s)} {F(5 * s)}'
            f'q{F(2 * s)} {F(5 * s)} {F(-3 * s)} {F(8 * s)}q{F(-2 * s)} {F(2 * s)} {F(-5 * s)} {F(4 * s)}q{F(-7 * s)} {F(3 * s)} {F(-9 * s)} {F(-7 * s)}z" fill="{c}"/><circle cx="{F(x)}" cy="{F(y - 3 * s)}" r="{F(2 * s)}" '
            f'fill="#2a1a10"/><rect x="{F(x - .8 * s)}" y="{F(y - 26 * s)}" width="{F(1.6 * s)}" height="{F(22 * s)}" fill="#3a2a1a"/><rect x="{F(x - 1.4 * s)}" y="{F(y - 30 * s)}" width="{F(2.8 * s)}" height="{F(5 * s)}" fill="#2a1a10"/></g>')


def music_note(x, y, c, dur, delay):
    note = f'<path d="M0 0v-12l8-3v12" stroke="{c}" stroke-width="1.4" fill="none"/><ellipse cx="-2" cy="0" rx="3" ry="2.2" fill="{c}"/><ellipse cx="6" cy="-3" rx="3" ry="2.2" fill="{c}"/>'
    return motion(f'<g transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" values="{x} {y};{x + 14} {y - 50};{x - 6} {y - 100}" '
        f'dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;0" dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/>{note}</g>')


def music_day(dark):
    defs = day_sky(dark, "#f0a878", "#f6cca0", "#fbe4c0", "#0c0e30", "#2a2050", "#5a3a5a") + common_defs(dark, "#3a2a3a")
    o = sky()
    if dark:
        o += stars(50, 21, "#fff", 140)
    else:
        o += cloud(160, 60, .8, "#fff0e0", .9, 20, 90)
    walls = ["#e8c8a0", "#f2dcb0", "#d8a888", "#e8d0b8"]
    for k in range(14):
        o += facade(-360 + k * 80, 360, 76, 160 + (k * 29) % 50, walls[k % 4], "#8a4a3a", dark, k + 40, shutters=["#5a7a8a", "#7a5a3a"][k % 2])
    o += f'<rect x="-360" y="360" width="1080" height="120" fill="{big(nightc("#a89a88", dark))}"/>' + FE.cobbles(366, 480, -360, 720, nightc("#a89a88", dark), nightc("#8a7c6a", dark), 22)
    for x in (-300, -80, 140, 380):
        o += string_lights(x, 150, x + 220, 150, 26, 14, dark)
    # the stage: plank floor, a truss with spotlights, speakers, a drum kit
    o += f'<rect x="440" y="340" width="290" height="44" fill="{nightc("#4a3a30", dark)}"/><path d="M440 340h290" stroke="{nightc("#8a6a4a", dark)}" stroke-width="3"/>'
    o += "".join(f'<path d="M{440 + k * 24} 342v42" stroke="#000" stroke-width=".8" opacity=".3"/>' for k in range(12))
    o += '<path d="M448 340V180h276V340" stroke="#5a5a64" stroke-width="5" fill="none"/><path d="M448 180h276" stroke="#3a3a44" stroke-width="9"/>'
    o += "".join(f'<path d="M{x} 184l-5 12h10z" fill="#1a1a20"/><path d="M{x - 4} 196h8" stroke="{"#ffe8a8" if dark else "#9a9aa4"}" stroke-width="2"/>' for x in (480, 540, 620, 690))
    o += "".join(f'<rect x="{x}" y="286" width="26" height="54" fill="#1e1e24"/><circle cx="{x + 13}" cy="{306}" r="8" fill="#3a3a44"/><circle cx="{x + 13}" cy="326" r="5" fill="#3a3a44"/>' for x in (448, 698))
    o += (f'<ellipse cx="610" cy="320" rx="20" ry="20" fill="{nightc("#c8303a", dark)}"/><ellipse cx="610" cy="320" rx="14" ry="14" fill="#f4f0ea"/><ellipse cx="584" cy="306" rx="10" ry="4" '
          f'fill="#d8b04a"/><path d="M584 306v34" stroke="#8a8a8a" stroke-width="1.4"/><ellipse cx="640" cy="300" rx="11" ry="4" fill="#d8b04a"/><path d="M640 300v40" stroke="#8a8a8a" stroke-width="1.4"/>')
    # the band: drummer behind, singer at the microphone, guitarist, accordionist
    sticks = lambda hr, hl, u: f'<path d="M{F(hr[0])} {F(hr[1])}l{F(-6 * u)} {F(4 * u)}M{F(hl[0])} {F(hl[1])}l{F(6 * u)} {F(4 * u)}" stroke="#d8b888" stroke-width="{F(.8 * u)}"/>'  # noqa: E731
    o += figure(612, 330, 150, "#2a2a30", "#2a2a3a", SKINS[3], HAIRS[0], pose=((-4, -64), (-4, -64)), hair_style="short", dark=dark, cast=False, hold=sticks)
    o += '<rect x="596" y="300" width="32" height="40" fill="#2a2a30"/><ellipse cx="612" cy="300" rx="16" ry="3" fill="#d8d4c8"/>'
    o += '<path d="M520 340v-90" stroke="#3a3a3a" stroke-width="2"/><path d="M514 340h12" stroke="#3a3a3a" stroke-width="3"/><ellipse cx="520" cy="248" rx="3" ry="4.4" fill="#3a3a3a"/>'
    o += figure(526, 342, 180, "#c83a5a", "#2a2a3a", SKINS[1], HAIRS[3], pose=((-14, -86), "chest"), hair_style="long", dress=-24, dark=dark, cast=False)
    o += figure(472, 342, 184, "#3a3a44", "#4a5a7a", SKINS[0], HAIRS[1], pose=((-8, -60), (-14, -66)), hair_style="short", beard="#2a1e14", dark=dark, cast=False,
                hold=lambda hr, hl, u: guitar(472 - 2 * u, 342 - 58 * u, 1.6 * u))
    acc = lambda hr, hl, u: (f'<rect x="{F(hl[0])}" y="{F(hl[1] - 9 * u)}" width="{F(hr[0] - hl[0])}" height="{F(16 * u)}" fill="#c8202a"/>'  # noqa: E731
                             + "".join(f'<path d="M{F(hl[0] + 3 * u + k * (hr[0] - hl[0] - 6 * u) / 6)} {F(hl[1] - 9 * u)}v{F(16 * u)}" stroke="#1a1a1a" stroke-width="{F(.6 * u)}"/>' for k in range(7))
                             + f'<rect x="{F(hl[0] - 2 * u)}" y="{F(hl[1] - 10 * u)}" width="{F(4 * u)}" height="{F(18 * u)}" fill="#f2f0ea"/>')
    o += figure(680, 342, 184, "#3a5a3a", "#2a2a2a", SKINS[2], HAIRS[6], pose=((-2, -62), (-18, -62)), hair_style="bald", hat="beret", dark=dark, cast=False, hold=acc)
    # the crowd, seen from behind
    tops = ["#3a5a8a", "#c84a3a", "#2a2a2a", "#e8a82a", "#5a8a4a", "#8a3a6a", "#f2f0ea"]
    for k in range(12):
        x = 420 + k * 26 + (k % 2) * 6
        o += FE.back_person(x, 480, 34 + (k * 7) % 8, nightc(tops[k % 7], dark), nightc(HAIRS[k % 7], dark), SKINS[k % 6])
    for k in range(6):
        o += music_note(500 + k * 36, 250 - (k % 2) * 20, "#2a2a30" if not dark else "#fff0c0", 4 + k % 3, k * 1.1)
    return svg(o, defs)


def eiffel(x, base, h, c, lit, dark):
    """The Eiffel Tower: four splayed legs with arches, platforms, the tapering shaft and lattice."""
    w = h * .42
    p1, p2 = base - h * .2, base - h * .45
    o = (f'<path d="M{F(x - w / 2)} {F(base)}C{F(x - w * .32)} {F(base - h * .12)} {F(x - w * .22)} {F(p1)} {F(x - w * .2)} {F(p1)}H{F(x + w * .2)}'
         f'C{F(x + w * .22)} {F(p1)} {F(x + w * .32)} {F(base - h * .12)} {F(x + w / 2)} {F(base)}h{F(-w * .14)}'
         f'Q{F(x)} {F(base - h * .2)} {F(x - w * .36)} {F(base)}z" fill="{c}"/>'
         f'<path d="M{F(x - w * .22)} {F(p1)}L{F(x - w * .07)} {F(p2)}H{F(x + w * .07)}L{F(x + w * .22)} {F(p1)}z" fill="{c}"/>'
         f'<path d="M{F(x - w * .07)} {F(p2)}L{F(x - w * .012)} {F(base - h)}H{F(x + w * .012)}L{F(x + w * .07)} {F(p2)}z" fill="{c}"/>'
         f'<rect x="{F(x - w * .25)}" y="{F(p1 - 4)}" width="{F(w * .5)}" height="5" fill="{c}"/><rect x="{F(x - w * .1)}" y="{F(p2 - 3)}" '
         f'width="{F(w * .2)}" height="4" fill="{c}"/><rect x="{F(x - 2)}" y="{F(base - h - 10)}" width="4" height="12" fill="{c}"/>')
    lat = "".join(f'M{F(x - w * .2 + k * w * .05)} {F(p1)}L{F(x - w * .07 + k * w * .0175)} {F(p2)}' for k in range(9))
    lat += "".join(f'M{F(x - w * (.07 - .07 * t))} {F(p2 - (p2 - base + h) * t)}L{F(x + w * (.07 - .07 * t))} {F(p2 - (p2 - base + h) * (t + .06))}' for t in [k / 12 for k in range(12)])
    o += f'<path d="{lat}" stroke="{blend(c, "#ffffff", .25)}" stroke-width=".6" opacity=".6"/>'
    if lit:
        r = random.Random(14)
        o += "".join(motion(f'<circle cx="{F(x + r.uniform(-1, 1) * w * .2 * (1 - t))}" cy="{F(base - h * t)}" r=".9" fill="#fff8d0">{SC.twinkle(.6 + r.random(), r.uniform(0, 1), .1)}</circle>')
                     for t in [r.uniform(.05, .95) for _ in range(30)])
    return o


def jets(dark):
    """La Patrouille de France: three jets crossing the sky trailing blue, white and red smoke."""
    o = ""
    for k in range(3):
        y = 96 + k * 12
        jet = (f'<path d="M0 0l-14-2-4-6h-3l2 7-8 1v2l8 1-2 7h3l4-6 14-2q4-1 0-2z" fill="#3a4250"/><path d="M-2 0h-26" stroke="#5a6270" stroke-width=".8"/>'
               f'<rect x="-280" y="-3" width="270" height="6" fill="url(#smoke{k})"/>')
        o += motion(f'<g transform="translate(300 {y})"><animateTransform attributeName="transform" type="translate" values="-100 {y + 30};900 {y - 20}" dur="9s" begin="-{2 + k * .15}s" repeatCount="indefinite"/>{jet}</g>')
    return o


def bastille_day(dark):
    defs = day_sky(dark, "#6aaae8", "#b4d8f4", "#eef4f8") + common_defs(dark, "#3a4a5a")
    for k, c in enumerate(("#2a5ad8", "#ffffff", "#e8303a")):
        defs += f'<linearGradient id="smoke{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c}" stop-opacity="0"/><stop offset="1" stop-color="{c}" stop-opacity=".9"/></linearGradient>'
    o = sky()
    if dark:
        o += stars(50, 14, "#fff", 140)
        for i, (fx, fy, rr, n, c, dl) in enumerate(((560, 110, 44, 26, "#4a7aff", 0), (650, 160, 34, 22, "#ffffff", 1.1), (470, 150, 30, 20, "#ff4a4a", 2.2), (680, 90, 26, 18, "#ffd86a", 1.6), (220, 120, 34, 20, "#ffffff", .7))):
            o += nicholas_firework(i, fx, fy, rr, n, c, dl, dark)
    else:
        o += cloud(150, 70, .9, "#ffffff", .9, 20, 90) + cloud(420, 46, .6, "#ffffff", .85, -10, 80) + jets(dark)
    o += ridge(270, 6, 10, 15, "#b8c8d8" if not dark else "#1a2244", op=.9)
    o += eiffel(560, 330, 240, "#6a5a4a" if not dark else "#2a2430", dark, dark)
    # Haussmann buildings: cream stone, zinc mansard roofs, balconies; the trees of the quays
    for k in range(15):
        x = -360 + k * 74
        if 470 < x < 640:
            continue
        o += facade(x, 360, 70, 130 + (k * 13) % 20, "#eee2cc", "#7a8494", dark, k + 60, balcony=True, floors=3)
    o += "".join(leafy(x, 380, 90, dark, 100 + x) for x in (-300, -120, 60, 240, 690))
    o += f'<rect x="-360" y="370" width="1080" height="110" fill="{big(nightc("#b0a490", dark))}"/>'
    o += '<path d="M-360 372H720" stroke="#fff" stroke-width="1" opacity=".3"/>'
    o += bunting(-360, 200, 720, 214, 26, 44, ["#2a5ad8", "#ffffff", "#e8303a"], "#5a5a5a", 12, 5, "tri")
    # the crowd waves little flags
    tops = ["#3a5a8a", "#f2f0ea", "#c84a3a", "#2a2a2a", "#e8a82a", "#5a8a4a"]
    for k in range(13):
        x = 420 + k * 24 + (k % 2) * 6
        o += FE.back_person(x, 480, 34 + (k * 7) % 8, nightc(tops[k % 6], dark), nightc(HAIRS[k % 7], dark), SKINS[k % 6])
        if k % 3 == 1:
            fx, fy = x + 8, 480 - 40
            o += f'<path d="M{fx} {fy + 14}v-20" stroke="#5a4a3a" stroke-width="1"/>' + motion(f'<g>{sway(fx, fy - 6, 8, 1.4 + k % 3 * .3, k * .2)}<rect x="{fx}" y="{fy - 6}" '
                f'width="4" height="9" fill="#2a5ad8"/><rect x="{fx + 4}" y="{fy - 6}" width="4" height="9" fill="#fff"/><rect x="{fx + 8}" y="{fy - 6}" width="4" height="9" fill="#e8303a"/></g>')
    flagk = lambda hr, hl, u: (f'<path d="M{F(hr[0])} {F(hr[1] + 3 * u)}v{F(-20 * u)}" stroke="#5a4a3a" stroke-width="{F(.8 * u)}"/>'  # noqa: E731
                               f'<rect x="{F(hr[0])}" y="{F(hr[1] - 17 * u)}" width="{F(4 * u)}" height="{F(9 * u)}" fill="#2a5ad8"/><rect x="{F(hr[0] + 4 * u)}" y="{F(hr[1] - 17 * u)}" '
                               f'width="{F(4 * u)}" height="{F(9 * u)}" fill="#fff"/><rect x="{F(hr[0] + 8 * u)}" y="{F(hr[1] - 17 * u)}" width="{F(4 * u)}" height="{F(9 * u)}" fill="#e8303a"/>')
    o += figure(380, 470, 126, "#f2f0ea", "#2a3a6a", SKINS[0], HAIRS[3], kind="child", pose=("up", "down"), hat="beret", hair_style="short", dark=dark, hold=flagk)
    return svg(o, defs)


def stein(x, y, s):
    return (f'<rect x="{F(x - 4 * s)}" y="{F(y - 12 * s)}" width="{F(8 * s)}" height="{F(12 * s)}" fill="#e8b830" opacity=".9"/>'
            f'<rect x="{F(x - 4 * s)}" y="{F(y - 15 * s)}" width="{F(8 * s)}" height="{F(4 * s)}" rx="{F(1.6 * s)}" fill="#fbfaf2"/><path d="M{F(x + 4 * s)} {F(y - 10 * s)}h{F(2.4 * s)}v{F(6 * s)}h{F(-2.4 * s)}" '
            f'stroke="#f2f0e6" stroke-width="{F(1.2 * s)}" fill="none"/><path d="M{F(x - 2.6 * s)} {F(y - 11 * s)}v{F(10 * s)}" stroke="#fff" stroke-width="{F(.8 * s)}" opacity=".5"/>')


def pretzel(x, y, s):
    return (f'<path d="M{F(x)} {F(y + 6 * s)}C{F(x - 14 * s)} {F(y - 2 * s)} {F(x - 10 * s)} {F(y - 12 * s)} {F(x - 4 * s)} {F(y - 10 * s)}C{F(x + 2 * s)} {F(y - 8 * s)} {F(x - 2 * s)} {F(y + 2 * s)} {F(x + 4 * s)} {F(y + 4 * s)}'
            f'M{F(x)} {F(y + 6 * s)}C{F(x + 14 * s)} {F(y - 2 * s)} {F(x + 10 * s)} {F(y - 12 * s)} {F(x + 4 * s)} {F(y - 10 * s)}C{F(x - 2 * s)} {F(y - 8 * s)} {F(x + 2 * s)} {F(y + 2 * s)} {F(x - 4 * s)} {F(y + 4 * s)}"'
            f' stroke="#8a4a14" stroke-width="{F(3.6 * s)}" fill="none" stroke-linecap="round"/>'
            + "".join(f'<circle cx="{F(x + dx * s)}" cy="{F(y + dy * s)}" r="{F(.5 * s)}" fill="#fff"/>' for dx, dy in ((-8, -4), (6, -8), (-3, 2), (8, -2), (0, -9))))


def oktoberfest(dark):
    defs = day_sky(dark, "#78b4ec", "#bcdcf4", "#f2f2ea") + common_defs(dark, "#3a4a5a")
    o = sky()
    if dark:
        o += stars(40, 12, "#fff", 150)
    else:
        o += cloud(160, 70, .9, "#ffffff", .9, 20, 90) + cloud(470, 50, .7, "#ffffff", .85, -12, 80)
    o += ridge(270, 10, 10, 13, "#a8c0a8" if not dark else "#1a2440", op=.9)
    # the Ferris wheel behind the tents
    cx, cy, rr = 250, 190, 100
    wheel = nightc("#d8d8e0", dark)
    o += f'<path d="M{cx - 50} 340L{cx} {cy}L{cx + 50} 340" stroke="{wheel}" stroke-width="4" fill="none"/>'
    o += f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{wheel}" stroke-width="3"/><circle cx="{cx}" cy="{cy}" r="{rr - 8}" fill="none" stroke="{wheel}" stroke-width="1.4"/>'
    o += "".join(f'<path d="M{cx} {cy}L{F(cx + rr * math.cos(a))} {F(cy + rr * math.sin(a))}" stroke="{wheel}" stroke-width="1"/>' for a in [k * math.pi / 12 for k in range(24)])
    for k in range(16):
        a = k * math.pi / 8
        gx, gy = cx + rr * math.cos(a), cy + rr * math.sin(a)
        o += f'<path d="M{F(gx)} {F(gy)}v6" stroke="{wheel}" stroke-width="1"/><rect x="{F(gx - 6)}" y="{F(gy + 6)}" width="12" height="9" rx="2" fill="{nightc(["#c83a3a", "#2a6ac8", "#e8a82a", "#2a9a5a"][k % 4], dark)}"/>'
        if dark:
            o += motion(f'<circle cx="{F(cx + (rr + 4) * math.cos(a))}" cy="{F(cy + (rr + 4) * math.sin(a))}" r="1.6" fill="#fff0b0">{SC.twinkle(1.2 + k % 3 * .3, k * .2)}</circle>')
    o += f'<circle cx="{cx}" cy="{cy}" r="6" fill="{wheel}"/>'
    # the festival tent: blue and white striped roof, timber front, flags
    o += f'<path d="M260 250L480 200L720 250V360H260z" fill="{nightc("#f4f2ea", dark)}"/>'
    o += "".join(f'<path d="M{260 + k * 23} {250 - min(k, 20 - k) * 2.3:.0f}L{272 + k * 23} {250 - min(k + .5, 19.5 - k) * 2.3:.0f}V262H{260 + k * 23}z" fill="{nightc("#2a6ac8", dark)}"/>' for k in range(0, 20, 2))
    o += f'<path d="M260 250L480 200L720 250" stroke="{nightc("#1a4a9a", dark)}" stroke-width="3" fill="none"/>'
    timber = nightc("#a8743a", dark)
    o += f'<rect x="260" y="262" width="460" height="98" fill="{timber}"/>' + "".join(f'<path d="M{260 + k * 20} 262v98" stroke="{blend(timber, "#000000", .25)}" stroke-width="1"/>' for k in range(24))
    for k in range(6):
        wx = 290 + k * 72
        o += f'<path d="M{wx} 330v-44q16-14 32 0v44z" fill="{"#ffc861" if dark else blend(timber, "#000000", .45)}"/>'
    o += f'<path d="M260 262h460" stroke="{blend(timber, "#ffffff", .3)}" stroke-width="3"/>'
    for k, fx in enumerate((300, 420, 560, 680)):
        o += f'<path d="M{fx} 262v-90" stroke="#e8e6e0" stroke-width="2.4"/>'
        rh = "".join(f'<path d="M{fx + (c * 5)} {176 + r_ * 6}l2.5-3 2.5 3-2.5 3z" fill="{"#2a6ac8" if (c + r_) % 2 else "#ffffff"}"/>' for c in range(4) for r_ in range(5))
        o += motion(f'<g>{sway(fx, 176, 5, 3 + k * .4, k)}{rh}</g>')
    o += f'<rect x="-360" y="360" width="1080" height="120" fill="{big(nightc("#c8b898", dark))}"/><path d="M-360 362H720" stroke="#fff" stroke-width="1" opacity=".3"/>'
    o += bunting(-360, 150, 260, 140, 18, 30, ["#2a6ac8", "#ffffff"], "#5a5a5a", 11, 5, "tri")
    # a beer bench with steins and a giant pretzel
    o += f'<rect x="420" y="392" width="200" height="8" fill="{nightc("#8a5a2a", dark)}"/><path d="M432 400v40M608 400v40" stroke="{nightc("#6a4420", dark)}" stroke-width="5"/>'
    o += stein(450, 392, 1.6) + stein(472, 392, 1.6) + pretzel(530, 380, 1.4)
    # a waitress in dirndl with an armful of steins, a man in lederhosen raising his
    steins = lambda hr, hl, u: "".join(stein(hr[0] + dx * u, hr[1] + 4 * u, 1.1 * u) for dx in (-6, 0, 6)) + "".join(stein(hl[0] + dx * u, hl[1] + 4 * u, 1.1 * u) for dx in (-6, 0, 6))  # noqa: E731
    o += figure(640, 460, 196, "#f6f2ea", "#2a5a3a", SKINS[0], HAIRS[4], pose=("forward", "forward"), dress=-18, apron="#4a7ac8", hair_style="braids", dark=dark, sleeves="#f6f2ea", hold=steins)
    o += figure(400, 470, 204, "#e8e2d4", "#5a3a22", SKINS[1], HAIRS[2], pose=("raise", "hip"), hat="tyrolean", beard="#5a3a22", hair_style="short", dark=dark,
                hold=lambda hr, hl, u: stein(hr[0], hr[1] + 3 * u, 1.3 * u))
    o += f'<path d="M393 {470 - 80 * 2.04:.0f}v{34 * 2.04:.0f}M407 {470 - 80 * 2.04:.0f}v{34 * 2.04:.0f}" stroke="#5a3a22" stroke-width="3"/>'
    return svg(o, defs)


# ------------------------------------------------------------------------------- Saint Lucy, Holi
def falu_house(x, base, w, h, dark, seed, candles=True):
    """A Swedish cottage: Falu red board siding, white trims and corners, snow on the roof, an
    advent candle arch in each window."""
    red = nightc("#9a2a22", dark, .35)
    snow = "#f6f8fc" if not dark else "#c8d2e6"
    o = f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{red}"/>' + "".join(f'<path d="M{x + k * 4} {base - h}v{h}" stroke="#000" stroke-width=".5" opacity=".2"/>' for k in range(int(w / 4)))
    o += f'<path d="M{x - 6} {base - h + 1}l{F(w / 2 + 6)} {F(-w * .45)}l{F(w / 2 + 6)} {F(w * .45)}z" fill="{nightc("#3a3a40", dark)}"/>'
    o += f'<path d="M{x - 7} {base - h + 1}l{F(w / 2 + 7)} {F(-w * .45 - 1)}l{F(w / 2 + 7)} {F(w * .45 + 1)}l-4 2-{F(w / 2 + 3)}-{F(w * .42)}-{F(w / 2 + 3)} {F(w * .42)}z" fill="{snow}"/>'
    o += f'<path d="M{x} {base}v-{h}M{x + w} {base}v-{h}" stroke="#f4f2ec" stroke-width="3"/>'
    for c in range(max(1, int(w / 40))):
        wx, wy = x + 10 + c * 40, base - h + 14
        o += (f'<rect x="{wx}" y="{wy}" width="20" height="24" fill="{"#ffc861" if dark else "#5a6a7a"}"/><rect x="{wx - 2}" y="{wy - 2}" width="24" '
              f'height="28" fill="none" stroke="#f4f2ec" stroke-width="3"/><path d="M{wx + 10} {wy}v24M{wx} {wy + 12}h20" stroke="#f4f2ec" stroke-width="1.6"/>')
        if candles:
            o += f'<path d="M{wx + 2} {wy + 22}l8-8 8 8z" fill="#3a2a1a"/>' + "".join(f'<rect x="{wx + 3 + k * 2.4:.1f}" y="{wy + 17 - min(k, 6 - k) * 1.6:.1f}" width="1" height="3" fill="#fff6d0"/>' for k in range(7))
    o += f'<rect x="{x + w - 22}" y="{base - 30}" width="14" height="30" fill="{blend(red, "#000000", .3)}"/><path d="M{x - 6} {base}h{w + 12}" stroke="{snow}" stroke-width="6"/>'
    return o


def saffron_bun(x, y, s):
    return (f'<path d="M{F(x - 5 * s)} {F(y)}c{F(-4 * s)} {F(-6 * s)} {F(4 * s)} {F(-7 * s)} {F(5 * s)} {F(-2 * s)}c{F(1 * s)} {F(5 * s)} {F(9 * s)} {F(4 * s)} {F(5 * s)} {F(-2 * s)}" stroke="#e8a420" stroke-width="{F(2.6 * s)}" '
        f'fill="none" stroke-linecap="round"/><circle cx="{F(x - 4.6 * s)}" cy="{F(y - 4 * s)}" r="{F(.9 * s)}" fill="#3a1a1a"/><circle cx="{F(x + 4.6 * s)}" cy="{F(y - 4 * s)}" r="{F(.9 * s)}" fill="#3a1a1a"/>')


def saint_lucy(dark):
    defs = lin("sky", [(0, "#7a96c8"), (.6, "#b0c4e4"), (1, "#f0d8d0")] if not dark else [(0, "#040a22"), (.6, "#10204a"), (1, "#243262")])
    defs += common_defs(dark, "#2a3a6a")
    o = sky() + FLAMES
    o += stars(50 if not dark else 90, 13, "#fff", 140 if not dark else 220)
    o += ridge(250, 12, 8, 13, "#5a7090" if not dark else "#141e40", op=.9)
    parts = {}
    for k in range(40):
        conifer(-350 + k * 28 + (k * 7) % 9, 286, 26 + (k * 11) % 16, "#2a4a4a" if not dark else "#0c1a2a", "#e8eef8" if not dark else "#b8c4dc", random.Random(k + 7), parts)
    o += "".join(f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in parts.items())
    for k in range(9):
        x = -340 + k * 112
        o += falu_house(x, 340, 86 + (k * 13) % 24, 56 + (k * 7) % 14, dark, k)
    snow = "#eef2fa" if not dark else "#c4cee4"
    o += f'<path d="M-360 338Q100 326 760 344V480H-360z" fill="{big(snow)}"/><path d="M-360 400Q200 386 760 412" stroke="#b8c4dc" stroke-width="1.4" fill="none"/>'
    # the procession: Lucia with her crown of candles and red sash, her attendants with candles,
    # a star boy with a star on a stick
    def cand(hr, hl, u):
        cx_ = (hr[0] + hl[0]) / 2
        return candle(cx_, hr[1] + 1 * u, 9 * u, "#fbf6e6", int(cx_)) + f'<ellipse cx="{F(cx_)}" cy="{F(hr[1] + 1.4 * u)}" rx="{F(3 * u)}" ry="{F(1 * u)}" fill="#f4f0e6"/>'
    o += figure(360, 452, 180, "#fbf9f4", "#fbf9f4", SKINS[0], HAIRS[4], pose=("front", "front"), dress=-2, hair_style="long", hat="wreath", belt="#f2f0ea", dark=dark, hold=cand)
    o += figure(418, 456, 186, "#fbf9f4", "#fbf9f4", SKINS[2], HAIRS[1], pose=("front", "front"), dress=-2, hair_style="long", hat="wreath", dark=dark, hold=cand)
    star_stick = lambda hr, hl, u: (f'<path d="M{F(hr[0])} {F(hr[1] + 4 * u)}v{F(-46 * u)}" stroke="#d8c8a0" stroke-width="{F(.9 * u)}"/>'  # noqa: E731
                                    + FE.star_david(hr[0], hr[1] - 44 * u, 0, "#000")[:0]
                                    + f'<path d="M{F(hr[0])} {F(hr[1] - 52 * u)}l{F(2 * u)} {F(5 * u)} {F(5.4 * u)} {F(.4 * u)}-{F(4.2 * u)} {F(3.4 * u)} {F(1.4 * u)} '
                                        f'{F(5.2 * u)}-{F(4.6 * u)}-{F(2.8 * u)}-{F(4.6 * u)} {F(2.8 * u)} {F(1.4 * u)}-{F(5.2 * u)}-{F(4.2 * u)}-{F(3.4 * u)} {F(5.4 * u)}-{F(.4 * u)}z" fill="url(#goldh)"/>')
    o += figure(478, 470, 134, "#fbf9f4", "#fbf9f4", SKINS[1], HAIRS[3], kind="child", pose=("raise", "down"), dress=-2, hat="cone", hair_style="short", dark=dark, hold=star_stick)
    buns = lambda hr, hl, u: (f'<ellipse cx="{F((hr[0] + hl[0]) / 2)}" cy="{F(hr[1])}" rx="{F(12 * u)}" ry="{F(2.6 * u)}" fill="#c8a868"/>'  # noqa: E731
                              + "".join(saffron_bun((hr[0] + hl[0]) / 2 + dx * u, hr[1] - .6 * u, .5 * u) for dx in (-6, 0, 6)))
    o += figure(560, 452, 192, "#fbf9f4", "#fbf9f4", SKINS[0], HAIRS[4], pose=("front", "front"), dress=-2, hair_style="long", hat="candles", belt="#c8202a", dark=dark, smile=False, hold=buns)
    o += f'<path d="M{560 - 9.5 * 1.92:.0f} {452 - 48 * 1.92:.0f}q{9.5 * 1.92:.0f} 6 {19 * 1.92:.0f} 0" stroke="#c8202a" stroke-width="5" fill="none"/>'
    o += figure(640, 458, 186, "#fbf9f4", "#fbf9f4", SKINS[5], HAIRS[2], pose=("front", "front"), dress=-2, hair_style="bun", hat="wreath", dark=dark, hold=cand)
    r = random.Random(14)
    o += "".join(falling('<circle r="1.5" fill="#fff"/>', r.uniform(-50, 720), r.uniform(-40, 40), r.uniform(10, 18), r.uniform(0, 16), False) for _ in range(44))
    return svg(o, defs)


def gulal_puff(x, y, c, dur, delay, size=26):
    """A cloud of colored powder thrown in the air: billowing lumps that swell and fade."""
    r = random.Random(int(x * 3 + y))
    lumps = "".join(f'<ellipse cx="{F(r.uniform(-size, size) * .6)}" cy="{F(r.uniform(-size, size) * .4)}" rx="{F(r.uniform(.3, .6) * size)}" ry="{F(r.uniform(.25, .45) * size)}" fill="{c}"/>' for _ in range(7))
    return motion(f'<g transform="translate({x} {y})"><g opacity="0"><animate attributeName="opacity" values="0;.85;0" keyTimes="0;.2;1" dur="{dur}s" begin="-{delay}s" '
        f'repeatCount="indefinite"/><animateTransform attributeName="transform" type="scale" values=".2;1;1.5" keyTimes="0;.3;1" dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/>{lumps}</g></g>')


def splash(x, y, s, cols, seed):
    r = random.Random(seed)
    return "".join(f'<ellipse cx="{F(x + r.uniform(-6, 6) * s)}" cy="{F(y + r.uniform(-10, 10) * s)}" rx="{F(r.uniform(1.6, 3.4) * s)}" ry="{F(r.uniform(1.2, 2.6) * s)}" fill="{r.choice(cols)}" opacity=".8"/>' for _ in range(9))


def bonfire(x, base, s):
    """The Holika Dahan pyre: crossed logs and tall licking flames (no round glow)."""
    o = "".join(f'<path d="M{F(x + dx * s)} {F(base)}L{F(x + dx * .2 * s)} {F(base - 40 * s)}" stroke="#4a2a14" stroke-width="{F(5 * s)}" stroke-linecap="round"/>' for dx in (-30, -16, 0, 16, 30))
    for k, (c, h, w) in enumerate((("#e8401a", 80, 30), ("#ff8a1a", 62, 22), ("#ffd24a", 40, 12))):
        d = (f"M{F(x - w * s)} {F(base - 10 * s)}C{F(x - w * s)} {F(base - h * .5 * s)} {F(x - 4 * s)} {F(base - h * .6 * s)} {F(x)} "
             f"{F(base - h * s)}C{F(x + 6 * s)} {F(base - h * .6 * s)} {F(x + w * s)} {F(base - h * .4 * s)} {F(x + w * s)} {F(base - 10 * s)}z")
        o += motion(f'<path d="{d}" fill="{c}"><animateTransform attributeName="transform" type="skewX" values="0;4;-3;2;0" dur="{1.2 + k * .3:.1f}s" repeatCount="indefinite"/></path>') if k else f'<path d="{d}" fill="{c}"/>'
    o += "".join(motion(f'<circle cx="{F(x + dx * s)}" cy="{F(base - 60 * s)}" r="1.2" fill="#ffd24a"><animate attributeName="cy" values="{F(base - 60 * s)};{F(base - 140 * s)}" dur="{1.6 + k * .4:.1f}s" '
        f'begin="-{k * .5:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="{1.6 + k * .4:.1f}s" begin="-{k * .5:.1f}s" repeatCount="indefinite"/></circle>') for k, dx in enumerate((-10, 4, 14, -4)))
    return o


def holi(dark):
    defs = day_sky(dark, "#7ab8ec", "#c0def4", "#fbecd8") + common_defs(dark, "#5a4a5a")
    cols = ["#e8306a", "#f2b11a", "#2a9a4a", "#3a6ae8", "#9a3ac8", "#f06a1a"]
    o = sky() + FE.FLAMES
    if dark:
        o += stars(50, 25, "#fff", 160) + '<circle cx="140" cy="80" r="16" fill="#f8f2dc"/>'
    else:
        o += cloud(160, 70, .9, "#ffffff", .9, 20, 90)
    o += FE.haveli(-120, 360, dark)
    o += FE.haveli(140, 360, dark)
    o += f'<rect x="-360" y="358" width="1080" height="122" fill="{big(nightc("#d8bc98", dark))}"/><path d="M-360 360H720" stroke="#fff" stroke-width="1" opacity=".3"/>'
    r = random.Random(26)
    o += "".join(f'<ellipse cx="{F(r.uniform(-340, 720))}" cy="{F(r.uniform(372, 476))}" rx="{F(r.uniform(4, 16))}" ry="{F(r.uniform(1.6, 4))}" fill="{nightc(r.choice(cols), dark, .3)}" opacity=".55"/>' for _ in range(40))
    o += bunting(-360, 130, 720, 140, 22, 40, ["#f2b11a", "#e8306a", "#2a9a4a", "#f06a1a"], "#5a5a5a", 11, 5, "tri")
    if dark:
        o += bonfire(470, 380, .9)
    # brass plates heaped with powder
    for (px, c) in ((470, cols[0]), (500, cols[1]), (530, cols[3])):
        o += f'<ellipse cx="{px}" cy="452" rx="14" ry="4" fill="#c8a040"/><path d="M{px - 10} 451q10-14 20 0z" fill="{c}"/>'
    # friends in white, splashed with colors, throwing powder; a child with a water gun
    throw = lambda c: lambda hr, hl, u: f'<ellipse cx="{F(hr[0])}" cy="{F(hr[1] - 2 * u)}" rx="{F(3 * u)}" ry="{F(2 * u)}" fill="{c}"/>'  # noqa: E731
    people = [(560, 456, 196, SKINS[2], HAIRS[0], ("raise", "down"), "short", None, 1), (650, 460, 186, SKINS[3], HAIRS[1], ("up", "chest"), "long", -10, 3),
              (430, 466, 190, SKINS[4], HAIRS[0], ("out", "hip"), "short", None, 4)]
    for x, foot, h, sk, hr_, pose, hs, dr, ci in people:
        o += figure(x, foot, h, "#f8f6f0", "#f2efe6", sk, hr_, pose=pose, dress=dr, hair_style=hs, dark=dark, hold=throw(cols[ci]))
        u = h / 100
        o += splash(x, foot - 66 * u, u, cols, x) + splash(x + 3 * u, foot - 30 * u, u, cols, x + 1)
        o += f'<path d="M{F(x - 4 * u)} {F(foot - 96 * u)}q{F(4 * u)} {F(-3 * u)} {F(8 * u)} 0" stroke="{cols[(ci + 2) % 6]}" stroke-width="{F(1.6 * u)}" fill="none" opacity=".8"/>'
    gun = lambda hr, hl, u: (f'<rect x="{F(hr[0] - 2 * u)}" y="{F(hr[1] - 3 * u)}" width="{F(14 * u)}" height="{F(4 * u)}" rx="{F(1.6 * u)}" fill="#2a9a4a"/>'  # noqa: E731
                             + motion(f'<path d="M{F(hr[0] + 12 * u)} {F(hr[1] - 1 * u)}q{F(30 * u)} {F(-30 * u)} {F(60 * u)} {F(-8 * u)}" stroke="#e8306a" stroke-width="{F(2.4 * u)}" fill="none" stroke-linecap="round" stroke-dasharray="6 10">'
                                      f'<animate attributeName="stroke-dashoffset" values="32;0" dur=".6s" repeatCount="indefinite"/></path>'))
    o += figure(360, 466, 124, "#f8f6f0", "#f2efe6", SKINS[1], HAIRS[2], kind="child", pose=((10, -60), "down"), hair_style="short", dark=dark, hold=gun)
    o += splash(360, 420, 1.2, cols, 9)
    for k, (gx, gy) in enumerate(((600, 250), (520, 230), (690, 270), (450, 280), (640, 190))):
        o += gulal_puff(gx, gy, cols[k % 6], 3.2 + k % 3 * .6, k * .9, 30 + k % 2 * 10)
    return svg(o, defs)


# --------------------------------------------------------------------------------- Day of the Dead
def papel_picado(x0, y0, x1, y1, sag, n, cols):
    out = cord(x0, y0, x1, y1, sag, "#5a5a5a", .8)
    for i, (x, y, _t) in enumerate(curve_pts(x0, y0, x1, y1, sag, n)):
        c = cols[i % len(cols)]
        flag = (f'<path d="M{F(x - 9)} {F(y)}h18v18l-3 3-3-3-3 3-3-3-3 3-3-3z" fill="{c}"/><path d="M{F(x - 5)} {F(y + 5)}h3v3h-3zM{F(x + 2)} {F(y + 5)}h3v3h-3zM{F(x - 2)} '
            f'{F(y + 11)}q2 3 4 0" fill="#fff" stroke="#fff" stroke-width=".8" opacity=".85"/><circle cx="{F(x)}" cy="{F(y + 15)}" r="1.4" fill="#fff" opacity=".85"/>')
        out += motion(f'<g>{sway(x, y, 6, 3 + i % 3 * .4, i * .3)}{flag}</g>')
    return out


def marigold(x, y, r):
    return (f'<circle cx="{F(x)}" cy="{F(y)}" r="{F(r)}" fill="#e87a0a"/><circle cx="{F(x - r * .2)}" cy="{F(y - r * .2)}" r="{F(r * .7)}" fill="#f4a21a"/>'
            + "".join(f'<path d="M{F(x)} {F(y)}l{F(r * .9 * math.cos(a))} {F(r * .9 * math.sin(a))}" stroke="#c85a0a" stroke-width=".5"/>' for a in [k * math.pi / 4 for k in range(8)]))


def calavera(x, y, s, c):
    """A sugar skull decorated with colored icing: flower eyes, a heart nose, scalloped teeth."""
    return (f'<path d="M{F(x - 7 * s)} {F(y)}q{F(-1 * s)} {F(-12 * s)} {F(7 * s)} {F(-12 * s)}t{F(7 * s)} {F(12 * s)}q0 {F(4 * s)} '
        f'{F(-3 * s)} {F(5 * s)}v{F(3 * s)}h{F(-8 * s)}v{F(-3 * s)}q{F(-3 * s)} {F(-1 * s)} {F(-3 * s)} {F(-5 * s)}z" fill="#fbf8f0"/>'
        f'<circle cx="{F(x - 3 * s)}" cy="{F(y - 4 * s)}" r="{F(2.4 * s)}" fill="{c}"/><circle cx="{F(x + 3 * s)}" cy="{F(y - 4 * s)}" '
        f'r="{F(2.4 * s)}" fill="{c}"/><circle cx="{F(x - 3 * s)}" cy="{F(y - 4 * s)}" r="{F(1 * s)}" fill="#1a1a1a"/><circle cx="{F(x + 3 * s)}" '
        f'cy="{F(y - 4 * s)}" r="{F(1 * s)}" fill="#1a1a1a"/><path d="{SC.heart(x, y - .4 * s, 1.2 * s)}" fill="#e8306a"/><path '
        f'd="M{F(x - 3 * s)} {F(y + 4 * s)}h{F(6 * s)}M{F(x - 1.5 * s)} {F(y + 3 * s)}v{F(2.4 * s)}M{F(x)} {F(y + 3 * s)}v{F(2.4 * s)}M{F(x + 1.5 * s)} '
        f'{F(y + 3 * s)}v{F(2.4 * s)}" stroke="#3a8ac8" stroke-width="{F(.5 * s)}"/><path d="M{F(x - 5 * s)} {F(y - 9 * s)}q{F(5 * s)} '
        f'{F(-3 * s)} {F(10 * s)} 0" stroke="#2a9a4a" stroke-width="{F(.9 * s)}" fill="none" stroke-dasharray="{F(1 * s)} {F(.8 * s)}"/>')


def day_of_the_dead(dark):
    defs = day_sky(dark, "#5aa8e8", "#a8d4f4", "#f8e4c8", "#0a0a2a", "#24184a", "#4a2a4a") + common_defs(dark, "#4a2a3a")
    cols = ["#e8306a", "#f2b11a", "#2a9a8a", "#3a6ae8", "#9a3ac8", "#f06a1a"]
    o = sky() + FLAMES
    if dark:
        o += stars(60, 17, "#fff", 180)
    else:
        o += cloud(180, 60, .8, "#ffffff", .9, 20, 90)
    # a courtyard: colored plaster walls, an arcade, terracotta tiles
    walls = ["#e86a8a", "#3a9ac8", "#f2c24a", "#e8885a", "#6ab88a"]
    for k in range(10):
        x = -360 + k * 110
        wall = nightc(walls[k % 5], dark, .4)
        o += f'<rect x="{x}" y="{170 + (k * 23) % 40}" width="110" height="{190 - (k * 23) % 40}" fill="{wall}"/><rect x="{x}" y="{170 + (k * 23) % 40}" width="110" height="6" fill="{blend(wall, "#ffffff", .25)}"/>'
        o += f'<path d="M{x + 30} 360v-60q25-26 50 0v60z" fill="{blend(wall, "#000000", .4)}"/><rect x="{x + 18}" y="{200 + (k * 23) % 40}" width="20" height="26" fill="{"#ffc861" if dark else blend(wall, "#000000", .3)}"/>'
        o += f'<rect x="{x + 72}" y="{200 + (k * 23) % 40}" width="20" height="26" fill="{"#ffc861" if dark and k % 2 else blend(wall, "#000000", .3)}"/>'
    o += f'<rect x="-360" y="360" width="1080" height="120" fill="{big(nightc("#c8744a", dark, .4))}"/>'
    o += "".join(f'<path d="M-360 {370 + k * 16}H720" stroke="{nightc("#a85a3a", dark, .4)}" stroke-width="1"/>' for k in range(7))
    o += "".join(f'<path d="M{x + (k % 2) * 20} {370 + k * 16}v16" stroke="{nightc("#a85a3a", dark, .4)}" stroke-width="1"/>' for k in range(7) for x in range(-360, 720, 40))
    o += papel_picado(-360, 120, 720, 130, 20, 44, cols)
    # the ofrenda: three tiers draped with cloth, an arch of marigolds, candles, sugar skulls,
    # pan de muerto, framed photographs, a path of marigold petals
    o += (f'<rect x="480" y="300" width="230" height="90" fill="{nightc("#f2ece0", dark, .3)}"/><rect x="500" y="250" width="190" '
          f'height="52" fill="{nightc("#9a3ac8", dark, .3)}"/><rect x="520" y="210" width="150" height="42" fill="{nightc("#e8306a", dark, .3)}"/>')
    o += "".join(f'<path d="M{480 + k * 10} 300l5 8 5-8" fill="{nightc(cols[k % 6], dark, .3)}"/>' for k in range(23))
    arch = "".join(marigold(595 + 120 * math.cos(a), 300 - 150 * math.sin(a), 5) for a in [math.pi * k / 26 for k in range(27)])
    o += arch
    for (fx, fc) in ((548, "#c8a068"), (595, "#8a6a4a"), (642, "#c8a068")):
        o += f'<rect x="{fx - 12}" y="174" width="24" height="34" fill="{fc}"/><rect x="{fx - 9}" y="177" width="18" height="28" fill="{nightc("#d8d0c4", dark)}"/>'
        o += f'<circle cx="{fx}" cy="186" r="5" fill="{nightc("#8a7a6a", dark)}"/><path d="M{fx - 8} 205q8-14 16 0z" fill="{nightc("#8a7a6a", dark)}"/>'
    o += calavera(530, 246, 1.3, cols[2]) + calavera(660, 246, 1.3, cols[3]) + calavera(595, 296, 1.5, cols[0]) + calavera(520, 296, 1.2, cols[4]) + calavera(670, 296, 1.2, cols[1])
    o += ('<path d="M548 296q0-16 18-16t18 16z" fill="#d8903a"/><path d="M556 286l8-6M570 282l6 4M560 290h12" stroke="#a8641a" '
          'stroke-width="2.4" stroke-linecap="round"/><path d="M616 296q0-14 16-14t16 14z" fill="#d8903a"/><circle cx="632" cy="282" r="3" fill="#b8742a"/>')
    for k, cx_ in enumerate((492, 510, 690, 704, 540, 650, 595)):
        base_y = 386 if k < 4 else 340
        o += candle(cx_, base_y, 16 + k % 3 * 6, "#fbf2e0", k)
    for k in range(18):
        o += marigold(430 + k * 3 + (k % 3) * 6 - k * 6, 470 - k * 4, 3)
    o += "".join(marigold(x, 384, 4) for x in range(486, 706, 14))
    # a woman sets marigolds on the altar, a child holds a candle; monarch butterflies
    flowers = lambda hr, hl, u: "".join(marigold(hr[0] + dx * u, hr[1] - 3 * u + abs(dx) * .3 * u, 2 * u) for dx in (-3, 0, 3))  # noqa: E731
    o += figure(430, 462, 196, nightc("#2a6a8a", dark, 0), "#2a2a3a", SKINS[2], HAIRS[0], pose=("out", "down"), dress=-8, hair_style="braids", hat="wreath", dark=dark, hold=flowers)
    o += figure(370, 468, 126, "#f2b11a", "#2a2a3a", SKINS[3], HAIRS[0], kind="child", pose=("front", "front"), hair_style="short", dark=dark,
                hold=lambda hr, hl, u: candle((hr[0] + hl[0]) / 2, hr[1] + 1 * u, 8 * u, "#fbf2e0", 3))
    for k in range(3):
        o += butterfly(420 + k * 90, 200 + k * 24, "#f07a1a", 10 + k * 2, k * 2.5, 80)
    return svg(o, defs)


SCENES = {
    "saint-nicholas": saint_nicholas,
    "saint-lucy": saint_lucy,
    "epiphany": epiphany,
    "candlemas": candlemas,
    "carnival": carnival,
    "may-day": may_day,
    "mothers-day": mothers_day,
    "fathers-day": fathers_day,
    "music-day": music_day,
    "bastille-day": bastille_day,
    "back-to-school": back_to_school,
    "oktoberfest": oktoberfest,
    "thanksgiving": thanksgiving,
    "day-of-the-dead": day_of_the_dead,
    "holi": holi,
}

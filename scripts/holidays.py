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
import interiors as IN
import people as PE
import scenery as SC
import school
import street as ST
from birthday import frame
from fireworks import burst
from houses import art

lin, cloud, stars, conifer, blend = SC.lin, SC.cloud, SC.stars, SC.conifer, SC._blend
svg, motion, big = SC.svg, SC.motion, SC.big
F, sky, ridge, haze, sway, falling, cord, curve_pts = FE.F, FE.sky, FE.ridge, FE.haze, FE.sway, FE.falling, FE.cord, FE.curve_pts
SKINS, HAIRS, FLAMES, flame, fairy, bunting = FE.SKINS, FE.HAIRS, FE.FLAMES, FE.flame, FE.fairy, FE.bunting
town_house, street_lamp = FE.town_house, FE.street_lamp
nightc, figure, shadow, common_defs = PE.nightc, PE.figure, PE.shadow, PE.common_defs



# --------------------------------------------------------------------------------------- Saint Nicholas
# Realistic rendering: every figure is lit from the left (low winter sun, or the town lights at
# night), shaded with gradients for volume, and casts a long blue shadow on the snow to the right.
GOLD = PE.GOLD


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
    """A child in winter clothes, drawn by figure(): a parka, a knitted bonnet with a pompom and a
    matching scarf, snow boots. `pose`: up (right hand raised) or out (held out)."""
    held = (lambda hr, hl, u: hold(hr[0], hr[1], u * 100 / 70)) if hold else None
    return figure(x, foot, h, coat, pants, skin, hair, kind="child", coat=-34, pose=(pose, "down"), hat="bonnet", hat_color=knit, scarf=knit,
                  hair_style="long" if girl else "short", shoes="#3a2a22", dark=dark, hold=held)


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
    # the ears rise from the poll behind the eye and lean back towards the tail, the far one more
    ears = "".join(f'<g transform="rotate({24 + k * 12} {X(-50 + k * 2)} {Y(-95)})"><path d="M{X(-52 + k * 3)} {Y(-93)}C{X(-58 + k * 3)} '
        f'{Y(-108)} {X(-58 + k * 3)} {Y(-122)} {X(-53 + k * 3)} {Y(-130)}C{X(-48 + k * 3)} {Y(-122)} {X(-46 + k * 3)} {Y(-108)} '
        f'{X(-48 + k * 3)} {Y(-95)}L{X(-52 + k * 3)} {Y(-93)}z" fill="{hide_d if k else hide}"/><path d="M{X(-51.4 + k * 3)} {Y(-98)}C{X(-55 + k * 3)} {Y(-108)} {X(-55 + k * 3)} {Y(-118)} {X(-53 + k * 3)} {Y(-124)}C{X(-50 + k * 3)} '
        f'{Y(-116)} {X(-49 + k * 3)} {Y(-108)} {X(-50 + k * 3)} {Y(-98)}z" fill="{pale}" opacity=".8"/><path d="M{X(-56 + k * 3)} {Y(-124)}C{X(-55 + k * 3)} {Y(-127)} {X(-54 + k * 3)} {Y(-129)} '
        f'{X(-53 + k * 3)} {Y(-130)}C{X(-51 + k * 3)} {Y(-127)} {X(-50 + k * 3)} {Y(-125)} {X(-50 + k * 3)} {Y(-123)}z" fill="{mane}"/>{sway(x - 51 + k * 3, base - 96, 6, 3.4 + k * .7, k)}</g>' for k in (1, 0))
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
    # pulled down to the brows, its rim curving round the forehead, the white hair showing at the temples
    my = hy - 8.6
    mit = f"M{x - 13.6} {my + 2.6}L{x - 14.8} {my - 23}q6.8-13 14.8-25q8 12 14.8 25L{x + 13.6} {my + 2.6}Q{x} {my - 2.6} {x - 13.6} {my + 2.6}z"
    o += f'<path d="M{x - 13} {my + 4}Q{x} {my - 1} {x + 13} {my + 4}V{my}H{x - 13}z" fill="#8a4a34" opacity=".3"/>'
    o += f'<path d="{mit}" fill="url(#mitreg)"/><path d="M{x - 13.6} {my + 2.6}L{x - 14.8} {my - 23}q6.8-13 14.8-25V{my}Q{x - 7} {my} {x - 13.6} {my + 2.6}z" fill="#000" opacity=".1"/>'
    o += f'<path d="M{x - 13.6} {my - 23}q6-12 13.6-23q7.6 11 13.6 23" stroke="#f4f1ea" stroke-width="1.2" fill="none"/>'
    o += f'<path d="{mit}" stroke="url(#goldd)" stroke-width="2" stroke-linejoin="round" fill="none"/>'
    curve = lambda gx: my + 2.6 * (gx / 13.6) ** 2  # noqa: E731
    o += f'<path d="M{x - 14} {my + 2.8}Q{x} {my - 2.4} {x + 14} {my + 2.8}L{x + 14.4} {my - 4.4}Q{x} {my - 9.6} {x - 14.4} {my - 4.4}z" fill="url(#goldh)"/>'
    o += "".join(f'<circle cx="{x + gx}" cy="{F(curve(gx) - 7)}" r=".8" fill="#fbf6ea"/>' for gx in range(-12, 13, 3))
    o += "".join(f'<circle cx="{x + gx}" cy="{F(curve(gx) - 3.6)}" r="1.6" fill="{c}"/><circle cx="{x + gx - .5}" cy="{F(curve(gx) - 4.1)}" r=".5" fill="#fff"/>'
                 for gx, c in ((-9, "#2a8a4a"), (-3, "#b0202a"), (3, "#3a6ac8"), (9, "#2a8a4a")))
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


def shell(i, x, y, rr, n, c, dl):
    """A firework shell, drawn as those of New Year."""
    return burst(random.Random(i * 7 + 3), i, x, y, rr, n, ("peony", "chrys", "palm", "willow")[i % 4], c, blend(c, "#ffffff", .5), dl, 0 if SC.LAYER == "motion" else 1)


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
            o += SC.behind(shell(i, fx, fy, rr, n, c, dl), "M-460 480V262H454V166Q456 156 470 142Q484 156 486 166V240L512 208L538 240V166Q540 156 554 142Q568 156 570 166V222H820V480z")
    else:
        o += cloud(200, 90, .9, "#ffffff", .9, 20, 90) + cloud(520, 64, .7, "#ffffff", .85, 0, 80)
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
    o += kid(312, 466, 92, "#2f6a9a", "#26324a", "#c83a3a", SKINS[3], HAIRS[0], "up",
             lambda hx, hy, s: gingerbread_heart(hx + 1, hy - 9 * s, 1.15 * s), dark)
    o += kid(362, 471, 102, "#5a8a3a", "#3a3a4a", "#d8607a", SKINS[0], HAIRS[4], "up",
             lambda hx, hy, s: paper_lantern(hx, hy, s, dark, 0), dark, girl=True)
    o += kid(410, 466, 96, "#d0702a", "#2a2a3a", "#2f5fc8", SKINS[1], HAIRS[2], "out",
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
def plate(x, y, w):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w * .28:.1f}" fill="#e8e6e0"/><ellipse cx="{x}" cy="{y - .6:.1f}" rx="{w * .8:.1f}" ry="{w * .2:.1f}" fill="#fbfaf6"/>')


def candle(x, y, h, c, i, lit=True):
    o = (f'<rect x="{F(x - 2)}" y="{F(y - h)}" width="4" height="{F(h)}" fill="{c}"/><rect x="{F(x - 2)}" y="{F(y - h)}" width="1.4" height="{F(h)}" fill="#fff" opacity=".35"/>'
         f'<path d="M{F(x)} {F(y - h)}v-2" stroke="#2a2420" stroke-width=".7"/>')
    return o + (flame(x, y - h - 1.4, .8, i) if lit else "")


def string_lights(x0, y0, x1, y1, sag, n, dark):
    return fairy(x0, y0, x1, y1, sag, n, "#3a3a3a", ["#ffe08a", "#fff4c8", "#ffc861"], dark, .9)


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
    wall, motif, floor = ("#f3e6d2", "#e4d0b2", "#b98a58") if not dark else ("#3a2e40", "#4a3c50", "#4e3626")
    defs = IN.defs(dark, "#c8d8ea" if not dark else "#0a1030", "#eef2f8" if not dark else "#1e2a52") + common_defs(dark, "#6a5040")
    defs += SC.rad("galette", [(0, "#f2c060", 1), (.7, "#d89236", 1), (1, "#b06a1e", 1)])
    o = IN.room(dark, wall, motif, floor, -10, 96, 156, 178, IN.snowy(dark)) + IN.curtains(-10, 96, 156, 178, "#8a2a3a", dark) + FLAMES
    if dark:
        o += star_rays(34, 128, 11, "#fff6d0")
    # a wall shelf with the three kings coming to the crib, a garland of gold paper stars
    o += f'<rect x="250" y="196" width="150" height="6" fill="{nightc("#7a5232", dark)}"/><path d="M256 202l6 10M394 202l-6 10" stroke="{nightc("#5a3a22", dark)}" stroke-width="3"/>'
    o += santon_king(276, 196, "#6a2a8a", "#c83a3a", SKINS[0], "#e2b84a") + santon_king(300, 196, "#2a5a9a", "#e2b84a", SKINS[4], "#8a4a2a") + santon_king(324, 196, "#2a7a4a", "#6a2a8a", SKINS[2], "#c8c8d0")
    o += (f'<path d="M346 196v-20l14-8 14 8v20z" fill="{nightc("#a8845a", dark)}"/><path d="M344 177l16-10 16 10" stroke="{nightc("#6a4a2a", dark)}" stroke-width="2.4" '
        f'fill="none"/><ellipse cx="360" cy="192" rx="7" ry="3" fill="#e2c27a"/><circle cx="360" cy="189" r="2.4" fill="{SKINS[0]}"/>') + star_rays(360, 158, 5, "#e2b84a")
    for i, (x, y, _t) in enumerate(curve_pts(190, 60, 720, 66, 18, 14)):
        o += motion(f'<g>{sway(x, y, 6, 3.6 + i % 3 * .4, i * .3)}<path d="M{F(x)} {F(y)}v8" stroke="#a87e22" stroke-width=".7"/><path d="M{F(x)} {F(y + 6)}l2.4 5.2 5.6.6-4.2 3.8 1.2 5.6-5-2.8-5 2.8 1.2-5.6-4.2-3.8 5.6-.6z" fill="url(#goldh)"/></g>')
    o += cord(190, 60, 720, 66, 18, "#a87e22", .8)
    o += frame(430, 112, 84, 64, dark, "#a8c8e0", "#7a9a5a") + pendant_lamp(612, 0, 150, dark)
    # the mother behind the table, the table, the galette, crowns, cider
    o += figure(640, 430, 200, "#3a5a8a", "#2a2a3a", SKINS[1], HAIRS[2], pose=("front", "front"), hair_style="bun", dark=dark, cast=False,
                hold=lambda hr, hl, u: "")
    o += IN.table(480, 736, 354, "#f2ece0", dark, 82, "#c8202a")
    o += plate(530, 348, 15) + plate(694, 348, 14) + galette(608, 348, 27)
    o += '<path d="M578 354l22-8" stroke="#c8ccd4" stroke-width="1.8" stroke-linecap="round"/><path d="M570 357l9-3.2" stroke="#3a2a22" stroke-width="3" stroke-linecap="round"/>'
    o += paper_crown_flat(668, 346, .6) + '<path d="M524 346l12-4 2 5z" fill="#e8b460"/><path d="M524 346l12-4" stroke="#b06a1e" stroke-width="1.4"/>'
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
    wall, floor = ("#eae6dc", "#a8845e") if not dark else ("#2a3040", "#3e3024")
    defs = IN.defs(dark, "#c8d8ea" if not dark else "#0a1030", "#eef2f8" if not dark else "#1e2a52") + common_defs(dark, "#5a5a6a")
    o = IN.room(dark, wall, wall, floor, -50, 104, 144, 166, IN.snowy(dark), panels=False, sprigs=False)
    # white metro tiles behind the worktop, copper pans, a shelf with jars
    tile = "#d8dde2" if not dark else "#3a4050"
    o += f'<path d="{"".join(f"M180 {y}H720" for y in range(190, 300, 12))}" stroke="{tile}" stroke-width="1"/>'
    o += f'<path d="{"".join(f"M{x + (k % 2) * 12} {190 + k * 12}v12" for k in range(9) for x in range(180, 720, 24))}" stroke="{tile}" stroke-width="1"/>'
    o += IN.curtains(-50, 104, 144, 166, "#d8b040", dark) + FLAMES
    for (cx, r) in ((240, 16), (282, 13), (318, 11)):
        o += (f'<path d="M{cx} 110v{60 - r}" stroke="#6a4a30" stroke-width="1"/><circle cx="{cx}" cy="{170}" r="{r}" fill="{nightc("#c8743a", dark)}"/><circle '
              f'cx="{cx - r * .3}" cy="{170 - r * .3}" r="{r * .45}" fill="#fff" opacity=".18"/><path d="M{cx} {170 - r}v{-8}" stroke="{nightc("#a85a2a", dark)}" stroke-width="3"/>')
    o += '<path d="M218 110H340" stroke="#6a4a30" stroke-width="3" stroke-linecap="round"/><path d="M226 110v-9M332 110v-9" stroke="#6a4a30" stroke-width="2"/>'
    # candles of Candlemas on the window sill
    for k in range(4):
        o += candle(-38 + k * 40, 276, 16 + k % 2 * 6, "#f6f0e0", k)
    # a shelf of jars above the tiles
    o += f'<rect x="440" y="150" width="150" height="6" fill="{nightc("#8a6238", dark)}"/><path d="M452 156v9q0 4 6 4M578 156v9q0 4-6 4" stroke="{nightc("#5a3a22", dark)}" stroke-width="2.4" fill="none"/>'
    for jx, jh, c in ((452, 26, "#e8d2a0"), (474, 32, "#b8683a"), (498, 24, "#f2ece0"), (520, 30, "#7a3a28"), (546, 26, "#d8b85a"), (568, 20, "#8a9a5a")):
        o += (f'<path d="M{jx - 9} 150v{-jh}h18v{jh}z" fill="{nightc("#dfe8ec", dark)}" opacity=".7"/><path d="M{jx - 7.5} 149v{-jh * .7:.0f}h15v{jh * .7:.0f}z" fill="{nightc(c, dark)}"/><path d="M{jx - 10} {150 - jh}h20v-5h-20z" '
              f'fill="{nightc("#a87840", dark)}"/><path d="M{jx - 6} {148 - jh * .2:.0f}v{-jh * .5:.0f}" stroke="#fff" stroke-width="1.6" opacity=".5"/>')
    # worktop and stove
    top = "#d8cdbd" if not dark else "#4a4250"
    o += f'<rect x="180" y="300" width="560" height="84" fill="{nightc("#5a7a8a", dark)}"/><path d="M180 342H740" stroke="#000" stroke-width="1" opacity=".2"/>'
    o += "".join(f'<rect x="{196 + k * 72}" y="{312}" width="60" height="62" rx="2" fill="none" stroke="#000" stroke-width="1" opacity=".18"/><path d="M{220 + k * 72} {320}h12" stroke="#c8c8c8" stroke-width="3"/>' for k in range(7))
    o += f'<rect x="176" y="292" width="568" height="10" fill="{top}"/><path d="M176 292H744" stroke="#fff" stroke-width="1.2" opacity=".5"/>'
    o += (f'<rect x="562" y="312" width="136" height="64" rx="3" fill="{nightc("#3a3a40", dark)}"/><rect x="574" y="326" width="112" height="40" rx="3" fill="{"#1a1a20" if not dark else "#e8902a"}"/>'
          '<path d="M580 318h100" stroke="#c8c8cc" stroke-width="3" stroke-linecap="round"/><path d="M578 330l30 30" stroke="#fff" stroke-width="2" opacity=".12"/>')
    o += "".join(f'<path d="M{x} 212v18" stroke="#8a8a90" stroke-width="1"/>' for x in (390, 410, 430, 450)) + '<path d="M380 210h80" stroke="#8a8a90" stroke-width="2.4"/>'
    o += ('<path d="M390 230v22q-6 6 0 10q6-4 0-10" stroke="#9a9aa4" stroke-width="1.6" fill="#9a9aa4"/><path d="M410 230v20" stroke="#6a4a2a" stroke-width="2"/><rect x="406" y="248" width="8" height="12" rx="1" fill="#2a2a2a"/>'
          '<path d="M430 230v14" stroke="#9a9aa4" stroke-width="1.2"/><ellipse cx="430" cy="252" rx="5" ry="9" fill="none" stroke="#9a9aa4" '
          'stroke-width="1"/><path d="M450 230v26" stroke="#6a4a2a" stroke-width="2.2"/><ellipse cx="450" cy="258" rx="4" ry="3" fill="#6a4a2a"/>')
    o += (f'<path d="M500 292q-2-20 6-24h18q8 4 6 24z" fill="{nightc("#efe6d4", dark)}"/><path d="M506 268q9-6 18 0" stroke="#c8b898" stroke-width="1" fill="none"/><path d="M500 292h30" stroke="#d8ccb4" stroke-width="2"/>'
          f'<rect x="536" y="286" width="22" height="5" rx="2.5" fill="{nightc("#d8a868", dark)}"/><path d="M533 288.5h3M558 288.5h3" stroke="#a87840" stroke-width="2.4" stroke-linecap="round"/>')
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


def thanksgiving(dark):
    wall, motif, floor = ("#efe0c8", "#dcc49c", "#9a683e") if not dark else ("#3a2c28", "#4c3a32", "#442e1e")
    defs = IN.defs(dark, "#a8c8e4" if not dark else "#0a1030", "#f2e2c8" if not dark else "#2a2a4a", "#ffe2b0") + common_defs(dark, "#5a4030")
    defs += SC.rad("roast", [(0, "#e8a24a", 1), (.6, "#c06a1e", 1), (1, "#8a400e", 1)])
    o = IN.room(dark, wall, motif, floor, -20, 96, 176, 178, IN.fall(dark)) + IN.curtains(-20, 96, 176, 178, "#8a3e1c", dark) + FLAMES
    # a framed landscape, a wreath of autumn leaves on the wall, a sideboard
    o += frame(262, 116, 92, 68, dark, "#e8d2a0", "#b8602a")
    o += "".join(f'<ellipse cx="{F(400 + 26 * math.cos(a))}" cy="{F(150 + 26 * math.sin(a))}" rx="7" ry="4" transform="rotate({F(math.degrees(a) + 90)} {F(400 + 26 * math.cos(a))} {F(150 + 26 * math.sin(a))})"'
                 f' fill="{nightc(["#d8642a", "#e89a2a", "#b8402a", "#8a6a2a"][k % 4], dark)}"/>' for k, a in enumerate([k * math.pi / 9 for k in range(18)]))
    o += f'<path d="M392 178q8 8 16 0l-2 10-6-4-6 4z" fill="{nightc("#a8242c", dark)}"/>'
    # family: grandfather carving, mother bringing a pie, a child — the table in front of them
    knife = lambda hr, hl, u: (f'<path d="M{F(hr[0])} {F(hr[1])}l{F(8 * u)} {F(4 * u)}" stroke="#c8ccd4" stroke-width="{F(1.4 * u)}" stroke-linecap="round"/>'  # noqa: E731
                               f'<path d="M{F(hl[0])} {F(hl[1])}l{F(6 * u)} {F(5 * u)}" stroke="#8a8a8a" stroke-width="{F(.9 * u)}"/>')
    o += figure(560, 430, 200, "#6a3a2a", "#2a2a30", SKINS[0], HAIRS[6], pose=((-2, -60), (-4, -58)), hair_style="bald", beard="#d8d8d8", collar="#f2f0ea", dark=dark, cast=False, hold=knife)
    piehold = lambda hr, hl, u: pie((hr[0] + hl[0]) / 2, hr[1] - 2 * u, 12 * u, "#c8641e")  # noqa: E731
    o += figure(670, 432, 192, "#2a5a4a", "#2a2a3a", SKINS[2], HAIRS[1], pose=((-4, -60), (-4, -60)), hair_style="long", dark=dark, cast=False, hold=piehold)
    o += pendant_lamp(566, 0, 140, dark, "#7a4a2a")
    o += IN.table(452, 736, 354, "#f4ecdc", dark, 82, "#b8602a")
    o += turkey(566, 350, .72)
    o += pie(484, 350, 13, "#c8641e") + plate(660, 350, 14)
    o += ('<path d="M628 350q0-11 11-11t11 11z" fill="#f4f4f0"/><ellipse cx="639" cy="339" rx="9.5" ry="2.4" fill="#fbf2d8"/>'
          '<path d="M692 350q0-8 10-8t10 8z" fill="#e8e6e0"/><ellipse cx="702" cy="342" rx="8.5" ry="2.2" fill="#a8142a"/>')
    for (gx, gc) in ((500, "#e88a2a"), (510, "#c8a03a"), (614, "#d8642a")):
        o += f'<ellipse cx="{gx}" cy="346" rx="5.6" ry="4.4" fill="{gc}"/><path d="M{gx} 342v-3" stroke="#4a3a1a" stroke-width="1.4"/><path d="M{gx - 3} 345q3-2 6 0" stroke="#000" stroke-width=".6" fill="none" opacity=".2"/>'
    o += candle(524, 348, 16, "#f6ecd6", 0) + candle(604, 348, 13, "#f6ecd6", 2)
    o += cornucopia(690, 350, dark)
    for k, (gx, gr) in enumerate(((390, 14), (412, 10), (372, 9))):
        c = nightc(["#e8842a", "#d8a03a", "#c8642a"][k], dark)
        o += f'<ellipse cx="{gx}" cy="{466 - gr * .7:.0f}" rx="{gr}" ry="{gr * .75:.1f}" fill="{c}"/>' + "".join(f'<path d="M{gx + d} '
            f'{466 - gr * 1.4:.0f}q{d * .3:.1f} {gr * .7:.1f} 0 {gr * 1.4:.1f}" stroke="{blend(c, "#000000", .25)}" stroke-width=".8" fill="none"/>' for d in (-gr * .5, 0, gr * .5))
        o += f'<path d="M{gx} {466 - gr * 1.45:.0f}v-4" stroke="#4a3a1a" stroke-width="2"/>'
    o += figure(452, 464, 126, "#c8a03a", "#3a3a4a", SKINS[4], HAIRS[0], kind="child", pose=("wave", "down"), hair_style="braids", dress=-22, dark=dark)
    return svg(o, defs)


# ------------------------------------------------------------------------------------- outdoors
def leafy(x, base, h, dark, seed, tones=None, dots=None):
    """A broad tree in full leaf, lit from the top-left."""
    if tones is None:
        tones = ([("#3e6a32", "#5a8a3e", "#86b45a"), ("#4a7a36", "#6a9a46", "#9ac46a")] if not dark
                 else [("#14281a", "#1e3824", "#2a4a30"), ("#16301c", "#22402a", "#2e5236")])
    if h > 150:
        return art("green", x, base, h / 195, dark)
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
    o += wildflowers(96, 330, 478, 120, dark)
    o += (f'<path d="M594 372V306M696 372V306" stroke="{nightc("#7a5a3a", dark)}" stroke-width="3"/><path d="M582 306h126l-8 18h-110z" fill="{nightc("#f6f4ec", dark)}"/>'
          + "".join(f'<path d="M{582 + k * 21} 306h10.5l-1.4 18h-10.5z" fill="{nightc("#3a8a4a", dark)}"/>' for k in range(6))
          + '<path d="M590 324' + "".join("q4.6 5 9.2 0" for _ in range(12)) + f'" fill="{nightc("#2e7a3e", dark)}"/>')
    o += (f'<g transform="translate(520 206)"><path d="M0 0q8-6 14 0q-4 6-14 0z" fill="{nightc("#8a5a3a", dark)}"/><circle cx="12" cy="-3" r="3" fill="{nightc("#8a5a3a", dark)}"/>'
          f'<path d="M3 1q2 3 6 1" fill="{nightc("#e8843a", dark)}"/><path d="M15-3l3 1-3 1z" fill="#e8b42a"/><circle cx="13" cy="-4" r=".7" fill="#111"/><path d="M-2 0l-5-2v4z" fill="{nightc("#6a4a2a", dark)}"/></g>')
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
    if not dark:
        # a girl offers a bunch of muguet wrapped in paper with a ribbon
        bunch = lambda hr, hl, u: (f'<path d="M{F(hr[0] - 4 * u)} {F(hr[1] - 6 * u)}l{F(4 * u)} {F(10 * u)} {F(4 * u)} {F(-10 * u)}z" fill="#f4efe2"/>'  # noqa: E731
                                   + "".join(muguet(hr[0] + dx * u, hr[1] - 5 * u, .32 * u, dark) for dx in (-2, 0, 2))
                                   + f'<path d="M{F(hr[0] - 2 * u)} {F(hr[1])}h{F(4 * u)}" stroke="#d83a5a" stroke-width="{F(1 * u)}"/>')
        o += figure(500, 462, 128, "#f2f0ea", "#6a8ac8", SKINS[0], HAIRS[4], kind="child", pose=("out", "down"), dress=-20, hair_style="braids", hat="wreath", dark=dark, hold=bunch)
        basket = lambda hr, hl, u: (f'<path d="M{F(hl[0] - 9 * u)} {F(hl[1] + 2 * u)}h{F(18 * u)}l{F(-2 * u)} {F(9 * u)}h{F(-14 * u)}z" fill="{nightc("#c8964a", dark)}"/>'  # noqa: E731
                                    + "".join(f'<path d="M{F(hl[0] - 8.6 * u + k * .2 * u)} {F(hl[1] + (3.6 + k * 2) * u)}h{F((17.2 - k * .4) * u)}" stroke="{nightc("#8a6420", dark)}" stroke-width="{F(.5 * u)}"/>' for k in range(4))
                                    + f'<path d="M{F(hl[0] - 8 * u)} {F(hl[1] + 2 * u)}q{F(8 * u)} {F(-14 * u)} {F(16 * u)} 0" stroke="{nightc("#8a6420", dark)}" stroke-width="{F(.9 * u)}" fill="none"/>'
                                    + "".join(muguet(hl[0] + dx * u, hl[1] + 2 * u, .22 * u, dark) for dx in (-6, -2, 2, 6)))
        o += figure(430, 450, 200, "#7a9a5a", "#3a3a4a", SKINS[2], HAIRS[1], pose=("hip", (1, -50)), hair_style="ponytail", dark=dark, hold=basket)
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
    o += art("green", 700, 344, .95, dark)
    o += '<ellipse cx="620" cy="350" rx="150" ry="8" fill="#0b2239" opacity="0.14"/>' + art("blue-house", 472, 350 - 645 * .29, .29, dark)
    o += art("hydrangea", 482, 352, .8, dark) + art("hydrangea", 668, 352, .8, dark)
    o += picket_fence(-360, 470, 352, dark)
    o += rose_bush(80, 350, 30, "#e8507a", dark, 76) + rose_bush(-160, 350, 26, "#f2d24a", dark, 77) + rose_bush(300, 350, 30, "#f2a6c0", dark, 78)
    # a garden table set for breakfast, a heart garland between the tree and the house
    o += art("cherry", 400, 352, .95, dark)
    o += wildflowers(80, 360, 478, 70, dark)
    for k in range(40):
        tx = -350 + k * 23
        if 460 < tx < 730:
            continue
        c = nightc(["#e8304a", "#f2c42a", "#f28ab0", "#e8642a"][k % 4], dark)
        o += f'<path d="M{tx} 368v-16" stroke="#3a7a2a" stroke-width="1.4"/><path d="M{tx - 4} 360q-2-6 4-4q6-2 4 4" fill="#4a8a3a"/><path d="M{tx - 3.4} 352q0-7 3.4-7t3.4 7q-3.4 3-6.8 0z" fill="{c}"/>'
    o += (f'<ellipse cx="455" cy="392" rx="30" ry="6" fill="{nightc("#f4f2ec", dark)}"/><path d="M455 392v40M440 432h30" stroke="{nightc("#6a6a70", dark)}" stroke-width="2.4"/>'
          f'<path d="M444 388q0-10 8-10h6q8 0 8 10z" fill="{nightc("#f6f2ea", dark)}"/><path d="M466 382q8-2 8 6" stroke="{nightc("#f6f2ea", dark)}" stroke-width="2" fill="none"/>'
          f'<path d="M434 390h10l-1 3h-8z" fill="#fff"/><path d="M474 390q4-4 8 0" fill="#d8903a"/>' + "".join(f'<path d="{SC.heart(452 + k * 4, 383, 1.2)}" fill="#e8507a"/>' for k in range(2)))
    o += (f'<path d="M700 352h16l-2 -20h-12z" fill="{nightc("#5a9a8a", dark)}"/><path d="M702 334l-10-10" stroke="{nightc("#5a9a8a", dark)}" '
        f'stroke-width="2.4"/><path d="M714 334q8-2 6 10" stroke="{nightc("#4a8a7a", dark)}" stroke-width="2" fill="none"/>')
    o += cord(440, 236, 600, 262, 14, "#c8a080")
    for i, (x, y, _t) in enumerate(curve_pts(440, 236, 600, 262, 14, 8)):
        o += motion(f'<g>{sway(x, y, 7, 3.6 + i % 3 * .4, i * .3)}<path d="M{F(x)} {F(y)}v5" stroke="#c8a080" stroke-width=".7"/><path '
            f'd="{SC.heart(x, y + 13, 7)}" fill="{nightc("#e8507a", dark)}"/><path d="{SC.heart(x - 1.6, y + 11, 2.4)}" fill="#fff" opacity=".3"/></g>')
    # by day the child gives a bouquet and a card to their mother; in the evening the child is in bed and she keeps the bouquet
    gift = lambda hr, hl, u: bouquet(hr[0], hr[1] - 2 * u, 1.3 * u, dark) + (  # noqa: E731
        f'<g transform="rotate(-8 {F(hl[0])} {F(hl[1])})"><rect x="{F(hl[0] - 5 * u)}" y="{F(hl[1] - 7 * u)}" width="{F(10 * u)}" height="{F(7 * u)}" fill="#fbf6ee"/>'
        f'<path d="{SC.heart(hl[0], hl[1] - 3.4 * u, 2.4 * u)}" fill="#e8507a"/></g>')
    if not dark:
        o += figure(540, 462, 126, "#f2c84a", "#3a5a8a", SKINS[1], HAIRS[2], kind="child", pose=("raise", "forward"), hair_style="short", dark=dark, hold=gift)
    o += figure(640, 452, 200, "#d86a8a", "#3a3a4a", SKINS[1], HAIRS[1], pose=("chest", "down"), dress=-14, hair_style="long", dark=dark,
                hold=(lambda hr, hl, u: bouquet(hr[0], hr[1] - 1 * u, .8 * u, dark)) if dark else None)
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
    o += art("pine", 474, 250, .72, dark) + art("pine-left", 712, 250, 1.0, dark) + f'<path d="M440 252Q500 241 600 242T720 240V254H500Z" fill="{"#8a9a5c" if not dark else "#16261e"}"/>' + art("mobile-home", 556, 247-278*.27, .27, dark)
    o += '<rect x="-360" y="246" width="1080" height="234" fill="url(#lake)"/>'
    o += f'<path d="M-360 246H720" stroke="{"#fff2d0" if not dark else "#3a3a6a"}" stroke-width="1" opacity=".6"/>'
    # reflections of the forest, sun glitter (or the moon's path)
    o += "".join(f'<path d="M{-350 + k * 23} 250v{14 + (k * 11) % 12}" stroke="{"#4a6a5a" if not dark else "#0e1a2e"}" stroke-width="7" opacity=".35"/>' for k in range(48))
    r = random.Random(8)
    gl = "#fff2c0" if not dark else "#e8e6d0"
    # the water is alive: the glitter sparkles, ripples slide along, swell and fade by turns — behind the jetty and what stands on it
    glint = [f"M{F(496 + r.uniform(-30, 30) * (1 + k / 20))} {F(254 + k * 4)}h{F(r.uniform(6, 18))}" for k in range(40)]
    ripple = [f"M{F(r.uniform(-360, 720))} {F(r.uniform(262, 470))}h{F(r.uniform(10, 34))}" for _ in range(130)]
    water = "".join(f'<path d="{"".join(glint[k::4])}" stroke="{gl}" stroke-width="1.4" opacity=".7"><animate attributeName="opacity" values=".8;.2;.6;.1;.8" dur="{2.3 + k * .5:.1f}s" '
                    f'begin="-{k * .7:.1f}s" repeatCount="indefinite"/></path>' for k in range(4))
    water += "".join(f'<path d="{"".join(ripple[k::6])}" stroke="#fff" stroke-width=".9" stroke-linecap="round" opacity="{.25 if not dark else .1}"><animateTransform attributeName="transform" type="translate" '
                     f'values="-9 0;13 0" dur="{5 + k * .6:.1f}s" begin="-{k * 1.3:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;{.42 if not dark else .2};0" '
                     f'dur="{5 + k * .6:.1f}s" begin="-{k * 1.3:.1f}s" repeatCount="indefinite"/></path>' for k in range(6))
    o += SC.behind(water, "M415 386L455 383V362H515V377L608 370V354H700V361L820 350V446H415z")
    # a fish jumps, rings spread
    o += motion('<g transform="translate(360 300)"><g opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.05;.3;.35;1" dur="5s" repeatCount="indefinite"/><animateTransform '
        'attributeName="transform" type="translate" values="0 10;14 -22;28 10;28 10" keyTimes="0;.17;.33;1" dur="5s" repeatCount="indefinite"/><path d="M-7 0q7-6 14 0q-7 6-14 0zM7 0l5-4v8z" fill="#8a9aa8"/></g>'
                '<ellipse cx="28" cy="12" rx="2" ry=".6" fill="none" stroke="#fff" stroke-width=".8" opacity="0"><animate attributeName="rx" values="2;2;24" keyTimes="0;.33;1" dur="5s" repeatCount="indefinite"/><animate '
                'attributeName="ry" values=".6;.6;5" keyTimes="0;.33;1" dur="5s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0;.7;0" keyTimes="0;.32;.4;1" dur="5s" repeatCount="indefinite"/></ellipse></g>')
    # reeds on the left bank: a breeze runs through them from left to right, every third one bears its bulrush
    green, brown = ("#5a6a2a", "#6a4a2a") if not dark else ("#14200e", "#1a120c")
    for z in range(8):
        stalks, heads = "", ""
        for x in range(-360 + z * 81, -360 + (z + 1) * 81, 9):
            lean, tall = (x % 11) - 5, 50 + x % 30
            stalks += f"M{x} 6q{(x % 7) - 3} -34 {lean} -{tall + 6}"
            if x % 27 == 18:
                heads += f"M{x + lean} {-tall - 8}v11"
        o += motion(f'<g transform="translate(0 474)" fill="none"><g><animateTransform attributeName="transform" type="skewX" values="0;-5;-1.5;-4;1.5;0" dur="{4.6 + z % 3 * .4:.1f}s" begin="{-4 + z * .45:.2f}s" '
                    f'calcMode="spline" keyTimes="0;.25;.45;.62;.85;1" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1" repeatCount="indefinite"/>'
                    f'<path d="{stalks}" stroke="{green}" stroke-width="1.6"/><path d="{heads}" stroke="{brown}" stroke-width="3.2" stroke-linecap="round"/></g></g>')
    # a rowing boat, rocking on the ripples
    o += motion('<g><animateTransform attributeName="transform" type="rotate" values="-1.6 180 304;1.6 180 304;-1.6 180 304" dur="4.4s" repeatCount="indefinite"/>'
                f'<path d="M150 300h60l-8 8h-44z" fill="{nightc("#8a5a3a", dark)}"/><path d="M152 300h56" stroke="{nightc("#c8a06a", dark)}" stroke-width="1.6"/></g>'
                '<path d="M150 310q30 4 60-2" stroke="#fff" stroke-width=".8" opacity=".3" fill="none"><animate attributeName="opacity" values=".4;.1;.4" dur="2.2s" repeatCount="indefinite"/></path>'
                # rings round the float of the fishing line
                + "".join(f'<ellipse cx="330" cy="332" rx="3" ry=".8" fill="none" stroke="#fff" stroke-width=".7" opacity="0"><animate attributeName="rx" values="2;15" dur="3.6s" begin="-{k * 1.8}s" repeatCount="indefinite"/>'
                          f'<animate attributeName="ry" values=".5;3.6" dur="3.6s" begin="-{k * 1.8}s" repeatCount="indefinite"/>'
                          f'<animate attributeName="opacity" values=".7;0" dur="3.6s" begin="-{k * 1.8}s" repeatCount="indefinite"/></ellipse>' for k in range(2)))
    # the wooden jetty
    deck = nightc("#9a7048", dark)
    o += f'<path d="M420 386L720 360V400L420 420z" fill="{deck}"/>' + "".join(f'<path d="M{420 + k * 25} {386 - k * 2.1:.0f}v{34 - k * .9:.0f}" stroke="{blend(deck, "#000000", .3)}" stroke-width="1"/>' for k in range(12))
    o += f'<path d="M420 386L720 360" stroke="{blend(deck, "#ffffff", .25)}" stroke-width="1.4"/>' + "".join(f'<path d="M{x} {420 - (x - 420) * .066:.0f}v26" stroke="{blend(deck, "#000000", .35)}" stroke-width="5"/>' for x in (430, 560, 690))
    o += '<path d="M420 420L720 400V404L420 424z" fill="#000" opacity=".2"/>'
    # a pair of ducks far out swims to the left, a family nearer to the right, behind whoever stands on the jetty
    o += swim(duck(0, 0, .62, dark) + duck(-26, 1, .6, dark, "hen", 1), 279, 60, 95, 45, left=True)
    o += swim(duck(0, 0, 1, dark, "hen") + "".join(duck(-30 - k * 17, (k % 2) * 1.5, .55, dark, "duckling", k * .5) for k in range(4)) + duck(-112, 0, 1, dark, "drake", 1.2),
              323, 262, 85, 150)
    # father casting a line, child with a landing net and a bucket; a lantern on the jetty
    def rod(hr, hl, u):
        """The rod held at the reel by the right hand, the butt against the hip, the left hand up
        the blank, the tip out over the water; the line falls to the float."""
        dx, dy = hl[0] - hr[0], hl[1] - hr[1]
        n = math.hypot(dx, dy) or 1
        ux, uy = dx / n, dy / n
        bx, by = hr[0] - ux * 14, hr[1] - uy * 14
        tx, ty = hr[0] + ux * 150, hr[1] + uy * 150
        mx, my = hr[0] + ux * 75, hr[1] + uy * 75 + 4
        return (f'<path d="M{F(bx)} {F(by)}Q{F(mx)} {F(my)} {F(tx)} {F(ty)}" stroke="#2a2018" stroke-width="2" fill="none" stroke-linecap="round"/>'
                f'<path d="M{F(bx)} {F(by)}L{F(hr[0] + ux * 10)} {F(hr[1] + uy * 10)}" stroke="#7a5a3a" stroke-width="3.4" stroke-linecap="round"/>'
                f'<circle cx="{F(hr[0] + ux * 3)}" cy="{F(hr[1] + uy * 3 + 4)}" r="3.4" fill="#3a3a40"/><path d="M{F(hr[0] + ux * 3)} {F(hr[1] + uy * 3 + 4)}l3 2" stroke="#8a8a90" stroke-width="1"/>'
                + "".join(f'<circle cx="{F(hr[0] + ux * d)}" cy="{F(hr[1] + uy * d + 2.6 * (d / 150) ** 2 * 6)}" r="1" fill="none" stroke="#8a8a90" stroke-width=".6"/>' for d in (40, 70, 100, 130))
                + f'<path d="M{F(tx)} {F(ty)}Q{F(tx - 30)} {F(ty + 60)} 330 330" stroke="#e8e8e8" stroke-width=".5" fill="none" opacity=".8"/>'
                '<path d="M330 330v-4" stroke="#d83a3a" stroke-width="2"/><circle cx="330" cy="331" r="1.6" fill="#fff"/>')
    # the ducks pass behind these: they belong to the moving layer too, drawn over it
    front = figure(540, 394, 196, "#4a6a8a", "#5a5040", SKINS[1], HAIRS[2], pose=((-8, -56), (6, -74)), hat="straw", beard="#4a3424", dark=dark, cast=False, hold=rod)
    net = lambda hr, hl, u: (f'<path d="M{F(hr[0])} {F(hr[1])}l{F(16 * u)} {F(-22 * u)}" stroke="#7a5a3a" stroke-width="{F(1 * u)}"/>'  # noqa: E731
                             f'<ellipse cx="{F(hr[0] + 19 * u)}" cy="{F(hr[1] - 26 * u)}" rx="{F(5 * u)}" ry="{F(4 * u)}" fill="none" stroke="#3a3a3a" stroke-width="{F(.7 * u)}"/>'
                             f'<path d="M{F(hr[0] + 14 * u)} {F(hr[1] - 26 * u)}q{F(5 * u)} {F(10 * u)} {F(10 * u)} 0" stroke="#5a5a5a" stroke-width="{F(.4 * u)}" fill="#fff" fill-opacity=".15"/>')
    front += dog(596, 388, 1.15, "#c8944a", dark, 1)
    o += (f'<rect x="488" y="378" width="22" height="12" rx="1.5" fill="{nightc("#3a7a4a", dark)}"/><path d="M488 382h22" stroke="#2a5a3a" stroke-width="1"/><rect x="496" y="375" width="6" height="3" fill="#2a2a2a"/>'
          f'<path d="M672 380l12-14M684 380l-12-14" stroke="{nightc("#5a5a62", dark)}" stroke-width="1.6"/><path d="M670 366h16" stroke="{nightc("#3a5a8a", dark)}" stroke-width="3"/>')
    if dark:  # the child is in bed: the landing net lies on the jetty
        o += (f'<path d="M618 380L652 372" stroke="{nightc("#7a5a3a", dark)}" stroke-width="2.4" stroke-linecap="round"/><ellipse cx="660" cy="370" rx="9" ry="4.5" fill="#fff" fill-opacity=".12" stroke="#3a3a3a" stroke-width="1.4"/>')
    else:
        front += figure(636, 384, 120, "#e8642a", "#3a4a6a", SKINS[1], HAIRS[3], kind="child", pose=("hip", "down"), hat="cap", dark=dark, cast=False, hold=net)
    o += motion(front)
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
        o += cloud(180, 60, .9, "#ffffff", .9, 0, 90) + cloud(470, 40, .7, "#ffffff", .85, 0, 80)
    o += ridge(250, 10, 8, 41, "#b0c8b8" if not dark else "#1a2440", op=.9)
    o += SC.grove(lambda x: 262 + 5 * math.sin(x / 60), -360, 240, dark, "#dcebf4" if not dark else "#1a2450", 43)
    o += school.school(dark, nightc, blend)
    o += school.yard(dark, nightc, blend)
    # plane trees with a few yellow leaves
    o += leafy(170, 372, 240, dark, 42, tones=[("#4a6a2a", "#6a8a3a", "#9ab45a"), ("#6a7a2a", "#9aa03a", "#d0c25a")] if not dark else None)
    leaf = '<path d="M0-4q4 2 0 8q-4-6 0-8z" fill="#d8b03a"/>'
    o += "".join(falling(leaf, 100 + k * 40, 30, 9 + k % 3, k * 2.3) for k in range(6))
    # a parent walks a child in, two pupils with satchels
    if not dark:  # in the evening everyone has gone home: the ball and a satchel stay in the yard
        o += bicycle(262, 376, 1.25, "#c83a3a", dark) + bicycle(310, 378, 1.15, "#2a6ac8", dark) + bicycle(354, 378, 1.05, "#3a9a5a", dark)
        o += '<path d="M244 376h132" stroke="#8a8a90" stroke-width="2"/>'
        o += figure(468, 366, 128, "#8a3a5a", "#2a2a3a", SKINS[2], HAIRS[1], pose=("down", "chest"), hair_style="bun", dress=-16, dark=dark, cast=False)
        o += figure(560, 452, 198, "#7a8a9a", "#2a2a3a", SKINS[0], HAIRS[1], pose=("down", (2, -46)), coat=-40, hair_style="short", beard="#3a2a1e", dark=dark)
        o += figure(610, 462, 120, "#e8a82a", "#2a4a7a", SKINS[0], HAIRS[4], kind="child", pose=((-8, -44), "down"), hair_style="ponytail", dark=dark,
                    hold_back=lambda hr, hl, u: backpack(610 - 1 * u, 462 - 60 * u, 1.3 * u, nightc("#d83a5a", dark)))
        o += figure(680, 456, 116, "#3a8a5a", "#3a3a4a", SKINS[4], HAIRS[0], kind="child", pose=("wave", "down"), hair_style="curly", dark=dark,
                    hold_back=lambda hr, hl, u: backpack(680, 456 - 60 * u, 1.3 * u, nightc("#2a6ac8", dark)))
        o += figure(494, 470, 122, "#c84a3a", "#2a2a3a", SKINS[3], HAIRS[0], kind="child", pose=("down", "down"), hair_style="short", dark=dark,
                    hold=lambda hr, hl, u: f'<rect x="{F(hr[0] - 1 * u)}" y="{F(hr[1] - 1 * u)}" width="{F(14 * u)}" height="{F(10 * u)}" rx="{F(1.4 * u)}" fill="{nightc("#7a4a2a", dark)}"/><path '
                        f'd="M{F(hr[0])} {F(hr[1])}h{F(4 * u)}" stroke="#3a2a1a" stroke-width="{F(1 * u)}"/><path d="M{F(hr[0] + 4 * u)} {F(hr[1] + 3 * u)}h{F(6 * u)}" stroke="#e2b84a" stroke-width="{F(.8 * u)}"/>')
    o += SC.veil(dark)
    return svg(o, defs)


# ---------------------------------------------------------------------------------- town & crowds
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
        o += cloud(200, 70, .9, "#ffffff", .9, 0, 90)
    o += ST.terrace([(80, ST.southern(80, h, wall, sh, "#b0583c", dark, k)) for k, (h, wall, sh) in enumerate(
        ((172, "#f4d3a8", "#3a7a6a"), (206, "#f0b8a4", "#4a6a9a"), (184, "#f7e4b0", "#7a8a3a"), (216, "#f6dcc6", "#3a6a7a"), (164, "#dcc9a2", "#8a4a3a")))],
        [0, 1, 2, 3, 4, 1, 0, 3, 2, 4, 1, 3, 0, 2]) + ST.paving(dark, "#bcae9b")
    o += bunting(-360, 140, 720, 150, 24, 40, cols, "#5a5a5a", 12, 5, "tri")
    # the float: a decorated platform on wheels, flowers along its skirt, the king on top
    o += f'<path d="M440 400h280v-40h-280z" fill="{nightc("#3a7ac8", dark)}"/><path d="M440 360h280v6h-280z" fill="{nightc("#2a5a9a", dark)}"/>'
    o += "".join(f'<path d="M{440 + k * 40} 367h40q-3 22-20 23t-20-23z" fill="{nightc(("#f2b12a", "#e8437a")[k % 2], dark)}"/>'
        f'<path d="M{446 + k * 40} 370q4 13 14 14M{452 + k * 40} 368q3 8 8 9" stroke="#fff" stroke-width="1.2" fill="none" opacity=".45"/>'
                 f'<path d="M{440 + k * 40} 364l-4 14 4-3 4 3z" fill="{nightc("#f8e08a", dark)}"/>' for k in range(7))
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
    for k in range(5):
        bx, by = (450, 476, 502, 690, 714)[k], 300 - (k % 2) * 22
        c = nightc(cols[k], dark, .2)
        o += f'<path d="M{bx} 360Q{bx + 6} {by + 40} {bx} {by + 14}" stroke="#8a8a8a" stroke-width=".7" fill="none"/>'
        o += motion(f'<g>{sway(bx, by + 14, 5, 3 + k * .4, k)}<ellipse cx="{bx}" cy="{by}" rx="11" ry="13" fill="{c}"/><ellipse '
            f'cx="{bx - 4}" cy="{by - 5}" rx="3" ry="4.4" fill="#fff" opacity=".35"/><path d="M{bx - 2} {by + 13}h4l-2 3z" fill="{c}"/></g>')
    r = random.Random(35)
    o += "".join(f'<rect x="{F(r.uniform(-340, 720))}" y="{F(r.uniform(420, 478))}" width="3" height="2" fill="{cols[k % 6]}" opacity=".85"/>' for k in range(90))
    tops = ["#3a5a8a", "#c84a3a", "#2a2a2a", "#e8a82a", "#5a8a4a", "#8a3a6a"]
    for k in range(8):
        o += FE.back_person(470 + k * 34, 480, 40 + (k * 7) % 8, nightc(tops[k % 6], dark), nightc(HAIRS[k % 7], dark), SKINS[k % 6], hat=cols[k % 6] if k % 3 == 0 else None)
    o += confetti(60, 34, cols)
    o += SC.veil(dark)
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
    o += ST.terrace([(80, ST.southern(80, h, wall, sh, "#94503a", dark, k)) for k, (h, wall, sh) in enumerate(
        ((164, "#ecd0a6", "#5a7a8a"), (196, "#dcae8c", "#7a5a3a"), (178, "#f4e0b6", "#4f7a68"), (204, "#ecd4bc", "#6a5a7a")))],
        [0, 1, 2, 3, 1, 0, 3, 2, 1, 3, 0, 2, 3, 1]) + ST.paving(dark, "#b0a18e")
    for x, w in ((-300, 220), (-80, 220), (140, 220), (360, 84)):  # up to the truss: none over the band
        o += string_lights(x, 150, x + w, 150, 26 * w / 220, round(14 * w / 220), dark)
    # the stage: plank floor, a truss with spotlights, speakers, a drum kit
    o += f'<rect x="440" y="340" width="290" height="44" fill="{nightc("#4a3a30", dark)}"/><path d="M440 340h290" stroke="{nightc("#8a6a4a", dark)}" stroke-width="3"/>'
    o += "".join(f'<path d="M{440 + k * 24} 342v42" stroke="#000" stroke-width=".8" opacity=".3"/>' for k in range(12))
    o += '<path d="M448 340V180h276V340" stroke="#5a5a64" stroke-width="5" fill="none"/><path d="M448 180h276" stroke="#3a3a44" stroke-width="9"/>'
    o += "".join(f'<path d="M{x} 184l-5 12h10z" fill="#1a1a20"/><path d="M{x - 4} 196h8" stroke="{"#ffe8a8" if dark else "#9a9aa4"}" stroke-width="2"/>' for x in (480, 540, 620, 690))
    o += "".join(f'<rect x="{x}" y="286" width="26" height="54" fill="#1e1e24"/><circle cx="{x + 13}" cy="{306}" r="8" fill="#3a3a44"/><circle cx="{x + 13}" cy="326" r="5" fill="#3a3a44"/>' for x in (448, 698))
    o += (f'<ellipse cx="610" cy="320" rx="20" ry="20" fill="{nightc("#c8303a", dark)}"/><ellipse cx="610" cy="320" rx="14" ry="14" fill="#f4f0ea"/><ellipse cx="584" cy="306" rx="10" ry="4" '
          f'fill="#d8b04a"/><path d="M584 306v34" stroke="#8a8a8a" stroke-width="1.4"/><ellipse cx="640" cy="300" rx="11" ry="4" fill="#d8b04a"/><path d="M640 300v40" stroke="#8a8a8a" stroke-width="1.4"/>')
    for (px, c) in ((240, "#c83a3a"), (330, "#2a6a8a"), (410, "#e8a82a")):
        o += bistro_table(px - 10, 392, dark) + chair(px - 30, 392, .6, "#3a3a3a", dark) + chair(px + 12, 392, .6, "#3a3a3a", dark) + parasol(px, 392, c, dark)
    o += '<path d="M520 340q-10 10 30 8t40 2" stroke="#1a1a1a" stroke-width="1.2" fill="none"/><path d="M460 340q30 6 60-2" stroke="#1a1a1a" stroke-width="1" fill="none"/>'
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
    o += SC.veil(dark)
    return svg(o, defs)


def tower_half(t):
    """Half the width of the Eiffel Tower at the height t (0 – 1), as a share of its base."""
    if t <= .175:
        return .295 + .205 * (1 - t / .175) ** 1.6
    if t <= .195:
        return .3
    if t <= .35:
        return .165 + .105 * (1 - (t - .195) / .155) ** 1.3
    if t <= .365:
        return .18
    if t <= .84:
        return .045 + .12 * (1 - (t - .365) / .475) ** 1.8
    return .045


def tower_outline(x, base, h):
    """The silhouette of the tower, for what passes behind it."""
    side = [(h * .38 * tower_half(k / 40), base - h * k / 40) for k in range(38)] + [(1.2, base - h * .93), (1.2, base - h)]
    return "M" + "L".join(f"{F(x + s * w)} {F(y)}" for s, pts in ((-1, side), (1, side[::-1])) for w, y in pts) + "z"


def eiffel(x, base, h, c, lit, dark, shelter):
    """The Eiffel Tower in its true proportions (a base a little over a third of the height): four
    splayed legs curving in under the first floor and its great arch, the pylons rising to the
    second floor around a tall opening, the shaft tapering to the top platform, the campanile and
    the antenna; every section braced with lattice, lit from the left. At night the tower glows gold
    and sparkles, and the beacon sweeps the sky, behind the shapes outlined by `shelter`."""
    W = h * .38
    body = c if not dark else "#a8742e"
    lite, deep = blend(body, "#ffffff", .35), blend(body, "#000000", .35)

    def arch(t):  # the great arch under the first floor, a semi-ellipse
        return .3 * math.sqrt(max(0, 1 - (t / .13) ** 2))

    def gap(t):  # the tall opening between the pylons, rounded at the top
        if t > .335:
            return 0
        k = (t - .195) / .14
        return .12 - .075 * k ** .9 if t < .32 else .045 * math.sqrt(max(0, 1 - ((t - .32) / .015) ** 2))

    P = lambda t, w: (x + w * W, base - t * h)  # noqa: E731

    def side(ts, fn, sg):
        return [P(t, sg * fn(t)) for t in ts]

    def path(pts):
        return "M" + "L".join(f"{F(px)} {F(py)}" for px, py in pts) + "Z"

    o = []
    # legs and the great arch (even-odd: the arch is a hole)
    ts = [i * .175 / 14 for i in range(15)]
    outline = side(ts, tower_half, -1) + side(ts[::-1], tower_half, 1)
    hole = [P(t, -arch(t)) for t in [i * .13 / 12 for i in range(13)]] + [P(t, arch(t)) for t in [i * .13 / 12 for i in range(12, -1, -1)]]
    o.append(f'<path d="{path(outline)}{path(hole)}" fill="{body}" fill-rule="evenodd"/>')
    # pylons between the first and second floors around their opening
    ts2 = [.195 + i * .155 / 12 for i in range(13)]
    tg = [.195 + i * .14 / 12 for i in range(13)]
    o.append(f'<path d="{path(side(ts2, tower_half, -1) + side(ts2[::-1], tower_half, 1))}{path(side(tg, gap, -1) + side(tg[::-1], gap, 1))}" fill="{body}" fill-rule="evenodd"/>')
    # the shaft
    ts3 = [.365 + i * .475 / 16 for i in range(17)]
    o.append(f'<path d="{path(side(ts3, tower_half, -1) + side(ts3[::-1], tower_half, 1))}" fill="{body}"/>')
    # lattice: X bracing between the edges of every section, then the light from the left
    lat = []

    def brace(ts, fo, fi, sg):
        for a, b in zip(ts, ts[1:], strict=False):
            oa, ob = P(a, sg * fo(a)), P(b, sg * fo(b))
            ia, ib = P(a, sg * fi(a)), P(b, sg * fi(b))
            lat.append(f"M{F(oa[0])} {F(oa[1])}L{F(ib[0])} {F(ib[1])}M{F(ia[0])} {F(ia[1])}L{F(ob[0])} {F(ob[1])}M{F(oa[0])} {F(oa[1])}L{F(ia[0])} {F(ia[1])}")
    for sg in (-1, 1):
        brace([.02 + i * .155 / 9 for i in range(10)], tower_half, lambda t: max(arch(t), tower_half(t) - .09), sg)
        brace([.2 + i * .14 / 7 for i in range(8)], tower_half, lambda t: max(gap(t), tower_half(t) * .55), sg)
        brace([.37 + i * .47 / 14 for i in range(15)], tower_half, lambda t: tower_half(t) * .45, sg)
        brace([.37 + i * .47 / 14 for i in range(15)], lambda t: tower_half(t) * .45, lambda t: 0, sg)
    o.append(f'<path d="{"".join(lat)}" stroke="{lite}" stroke-width=".55" opacity=".55" fill="none"/>')
    for sg, col in ((-1, lite), (1, deep)):
        for seg in (ts, ts2, ts3):
            o.append(f'<path d="{path(side(seg, tower_half, sg))[:-1]}" fill="none" stroke="{col}" stroke-width="1.4" opacity=".7"/>')
    # the first floor: a deep band with its arcade and railing; the second floor; the top platform
    for t0, t1, w in ((.175, .2, .31), (.348, .366, .19), (.838, .852, .062)):
        y0, y1 = base - t1 * h, base - t0 * h
        o.append(f'<rect x="{F(x - w * W)}" y="{F(y0)}" width="{F(2 * w * W)}" height="{F(y1 - y0)}" fill="{deep}"/>'
                 f'<path d="M{F(x - w * W)} {F(y0)}h{F(2 * w * W)}" stroke="{lite}" stroke-width="1"/>')
        n = int(w * W / 3.2)
        o.append(f'<path d="{"".join(f"M{F(x - w * W + (k + .5) * 2 * w * W / n - 1.2)} {F(y1)}v{F(-(y1 - y0) * .55)}q1.2-1.6 2.4 0v{F((y1 - y0) * .55)}" for k in range(n))}" fill="{lite}" opacity=".45"/>')
    # campanile, lantern and antenna
    ty = base - .852 * h
    o.append(f'<path d="M{F(x - .035 * W)} {F(ty)}l{F(.01 * W)} {F(-.045 * h)}h{F(.05 * W)}l{F(.01 * W)} {F(.045 * h)}z" fill="{body}"/>'
             f'<path d="M{F(x - .03 * W)} {F(ty - .045 * h)}q{F(.03 * W)} {F(-.02 * h)} {F(.06 * W)} 0z" fill="{deep}"/>'
             f'<path d="M{F(x)} {F(ty - .055 * h)}V{F(base - h)}" stroke="{body}" stroke-width="1.6"/><path d="M{F(x - 1.4)} {F(base - h * .965)}h2.8" stroke="{body}" stroke-width="2"/>')
    if lit:
        r = random.Random(14)
        pts = []
        for _ in range(46):
            t = r.uniform(.02, .95)
            w = tower_half(t) * r.uniform(-1, 1)
            pts.append((x + w * W, base - t * h))
        o.append("".join(motion(f'<circle cx="{F(px)}" cy="{F(py)}" r=".9" fill="#fff8d0">{SC.twinkle(.5 + r.random(), r.uniform(0, 1), .05)}</circle>') for px, py in pts))
        bx, by = x, base - .9 * h
        o.append(SC.behind(f'<g transform="translate({F(bx)} {F(by)})"><linearGradient id="beacon" x1="0" y1="0" x2="1" y2="0"><stop '
            f'offset="0" stop-color="#fff6d0" stop-opacity=".45"/><stop offset="1" stop-color="#fff6d0" stop-opacity="0"/></linearGradient>'
                        '<path d="M0 0L420 -16V16z" fill="url(#beacon)"><animateTransform attributeName="transform" type="rotate" values="0;360" dur="12s" repeatCount="indefinite"/></path></g>', shelter))
    return "".join(o)


def jets(dark):
    """La Patrouille de France: three jets crossing the sky trailing blue, white and red smoke, from beyond
    the left edge until their smoke has left the right one."""
    o = ""
    for k in range(3):
        y = 96 + k * 12
        jet = (f'<path d="M0 0l-14-2-4-6h-3l2 7-8 1v2l8 1-2 7h3l4-6 14-2q4-1 0-2z" fill="#3a4250"/><path d="M-2 0h-26" stroke="#5a6270" stroke-width=".8"/>'
               f'<rect x="-280" y="-3" width="270" height="6" fill="url(#smoke{k})"/>')
        o += motion(f'<g transform="translate(300 {y})"><animateTransform attributeName="transform" type="translate" values="-400 {y + 36};1030 {y - 24}" dur="13s" begin="-{4.5 + k * .1:.1f}s" repeatCount="indefinite"/>{jet}</g>')
    return o


def bastille_day(dark):
    defs = day_sky(dark, "#6aaae8", "#b4d8f4", "#eef4f8") + common_defs(dark, "#3a4a5a")
    for k, c in enumerate(("#2a5ad8", "#ffffff", "#e8303a")):
        defs += f'<linearGradient id="smoke{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c}" stop-opacity="0"/><stop offset="1" stop-color="{c}" stop-opacity=".9"/></linearGradient>'
    o = sky()
    roofs = "M-460 200H456V350H-460zM674 200H820V350H674z"
    hidden = roofs + tower_outline(560, 352, 300)  # fireworks and jets pass behind the tower and the buildings
    if dark:
        o += stars(50, 14, "#fff", 140)
        for i, (fx, fy, rr, n, c, dl) in enumerate(((560, 110, 44, 26, "#4a7aff", 0), (650, 160, 34, 22, "#ffffff", 1.1), (470, 150, 30, 20, "#ff4a4a", 2.2), (680, 90, 26, 18, "#ffd86a", 1.6), (220, 120, 34, 20, "#ffffff", .7))):
            o += SC.behind(shell(i, fx, fy, rr, n, c, dl), hidden)
    else:
        o += cloud(150, 70, .9, "#ffffff", .9, 20, 90) + cloud(420, 46, .6, "#ffffff", .85, -10, 80) + SC.behind(jets(dark), hidden)
    o += ridge(270, 6, 10, 15, "#b8c8d8" if not dark else "#1a2244", op=.9)
    # the lawns and clipped trees of the Champ-de-Mars at the foot of the tower
    far = ("#8fb48a", "#6f9a68") if not dark else ("#182c2a", "#12221f")
    o += "".join(f'<ellipse cx="{x}" cy="{338 - (x // 9) % 4}" rx="{13 + x % 5}" ry="{12 + x % 3}" fill="{far[(x // 18) % 2]}"/>' for x in range(420, 720, 18)) + f'<path d="M400 336H720V364H400z" fill="{far[1]}"/>'
    o += eiffel(560, 352, 300, "#5e4a3a", dark, dark, "M-460 200H456V336H652V286H674V200H820V540H-460z")
    # Haussmann buildings: cream stone, zinc mansard roofs, balconies; the trees of the quays
    o += ST.terrace([(74, ST.haussmann(74, h, dark, k)) for k, h in enumerate((132, 138, 126, 134))],
                    [0, 1, 2, 3, 1, 0, 3, 2, 1, 0, 3, 2, 1, 3, 0], skip=lambda x, w: 440 < x + w / 2 < 660)
    o += "".join(leafy(x, 380, 90, dark, 100 + x) for x in (-300, -120, 60, 240, 690))
    o += ST.paving(dark, "#b8ac98", 362)
    for fx in (-330, -182, 40, 188, 336):
        o += motion(f'<g>{sway(fx, 232, 4, 3 + (fx % 5) * .3, fx % 3)}<path d="M{fx} 232l4 -16" stroke="#5a5a5a" stroke-width="1"/><rect x="{fx + 4}" y="214" width="5" '
            f'height="12" fill="#2a5ad8"/><rect x="{fx + 9}" y="214" width="5" height="12" fill="#fff"/><rect x="{fx + 14}" y="214" width="5" height="12" fill="#e8303a"/></g>')
    for k, px in enumerate((150, 250, 350)):
        o += bistro_table(px - 10, 400, dark) + chair(px - 30, 400, .6, "#8a3a2a", dark) + chair(px + 12, 400, .6, "#8a3a2a", dark) + parasol(px, 400, "#c8303a" if k % 2 else "#f2f0ea", dark)
    o += '<path d="M-360 372H720" stroke="#fff" stroke-width="1" opacity=".3"/>'
    o += bunting(-360, 200, 720, 214, 26, 44, ["#2a5ad8", "#ffffff", "#e8303a"], "#5a5a5a", 12, 5, "tri")
    # the crowd waves little flags
    tops = ["#3a5a8a", "#f2f0ea", "#c84a3a", "#2a2a2a", "#e8a82a", "#5a8a4a"]
    for k in range(10):
        x = 492 + k * 24 + (k % 2) * 6
        o += FE.back_person(x, 480, 34 + (k * 7) % 8, nightc(tops[k % 6], dark), nightc(HAIRS[k % 7], dark), SKINS[k % 6])
        if k % 3 == 1:
            fx, fy = x + 8, 480 - 40
            o += f'<path d="M{fx} {fy + 14}v-20" stroke="#5a4a3a" stroke-width="1"/>' + motion(f'<g>{sway(fx, fy - 6, 8, 1.4 + k % 3 * .3, k * .2)}<rect x="{fx}" y="{fy - 6}" '
                f'width="4" height="9" fill="#2a5ad8"/><rect x="{fx + 4}" y="{fy - 6}" width="4" height="9" fill="#fff"/><rect x="{fx + 8}" y="{fy - 6}" width="4" height="9" fill="#e8303a"/></g>')
    flagk = lambda hr, hl, u: (f'<path d="M{F(hr[0])} {F(hr[1] + 3 * u)}v{F(-20 * u)}" stroke="#5a4a3a" stroke-width="{F(.8 * u)}"/>'  # noqa: E731
                               f'<rect x="{F(hr[0])}" y="{F(hr[1] - 17 * u)}" width="{F(4 * u)}" height="{F(9 * u)}" fill="#2a5ad8"/><rect x="{F(hr[0] + 4 * u)}" y="{F(hr[1] - 17 * u)}" '
                               f'width="{F(4 * u)}" height="{F(9 * u)}" fill="#fff"/><rect x="{F(hr[0] + 8 * u)}" y="{F(hr[1] - 17 * u)}" width="{F(4 * u)}" height="{F(9 * u)}" fill="#e8303a"/>')
    o += figure(440, 466, 198, "#2a3a6a", "#c8c0b0", SKINS[0], HAIRS[3], pose=("wave", (-8, -50)), hair_style="long", dress=-20, dark=dark,
                hold=lambda hr, hl, u: flagk(hr, hl, u))
    o += figure(380, 470, 126, "#f2f0ea", "#2a3a6a", SKINS[0], HAIRS[3], kind="child", pose=("up", "down"), hat="beret", hair_style="short", dark=dark, hold=flagk)
    o += SC.veil(dark)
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
        o += cloud(160, 70, .9, "#ffffff", .9, 0, 90) + cloud(470, 50, .7, "#ffffff", .85, -12, 80)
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
    # smaller tents and chestnut trees behind
    for tx, tw in ((-330, 190), (-60, 170)):
        o += f'<path d="M{tx} 326L{tx + tw / 2:.0f} 286L{tx + tw} 326V362H{tx}z" fill="{nightc("#efece2", dark)}"/>' + "".join(f'<path d="M{F(tx + tw / 2)} 286L{F(tx + q * tw / 10)} 326V340H{F(tx + (q + 1) * tw / 10)}V326z" '
            f'fill="{nightc("#c83a3a" if tx < -99 else "#2a6ac8", dark)}"/>' for q in range(0, 10, 2))
        o += f'<path d="M{tx} 340h{tw}v22h{-tw}z" fill="{nightc("#a8743a", dark)}"/>'
    o += leafy(104, 364, 96, dark, 61) + leafy(-120, 364, 104, dark, 62)
    o += f'<path d="M260 250L490 200L720 250V360H260z" fill="{nightc("#f4f2ea", dark)}"/>'
    o += "".join(f'<path d="M490 200L{260 + k * 23} 250V262H{283 + k * 23}V250z" fill="{nightc("#2a6ac8", dark)}"/>' for k in range(0, 20, 2))
    o += f'<path d="M260 250L490 200L720 250" stroke="{nightc("#1a4a9a", dark)}" stroke-width="3" fill="none"/>'
    timber = nightc("#a8743a", dark)
    o += f'<rect x="260" y="262" width="460" height="98" fill="{timber}"/>' + "".join(f'<path d="M{260 + k * 20} 262v98" stroke="{blend(timber, "#000000", .25)}" stroke-width="1"/>' for k in range(24))
    for k in range(6):
        wx = 290 + k * 72
        o += f'<path d="M{wx} 330v-44q16-14 32 0v44z" fill="{"#ffc861" if dark else blend(timber, "#000000", .45)}"/>'
    o += f'<path d="M260 262h460" stroke="{blend(timber, "#ffffff", .3)}" stroke-width="3"/>'
    # a garland of fir and ribbons under the eaves, the sign of the tent
    o += "".join(f'<path d="M{260 + k * 46} 266q23 20 46 0" stroke="{nightc("#3a6a3a", dark)}" stroke-width="6" fill="none"/>'
        f'<path d="M{260 + k * 46} 266q23 20 46 0" stroke="{nightc("#6a9a4a", dark)}" stroke-width="5" stroke-dasharray="1.4 3" fill="none"/>'
                 f'<path d="M{260 + k * 46} 262l-5 16 5-3 5 3z" fill="{nightc("#f4f2ea" if k % 2 else "#2a6ac8", dark)}"/>' for k in range(10))
    o += (f'<path d="M412 236h156v24H412z" fill="{nightc("#6a4420", dark)}"/><path d="M415 239h150v18H415z" fill="{nightc("#f8f2e0", dark, .2)}"/>'
          f'<text x="490" y="253" text-anchor="middle" font-family="Georgia,serif" font-size="14" font-weight="700" letter-spacing="1.5" fill="#1a4a9a">BIERZELT</text>')
    for k, fx in enumerate((300, 420, 560, 680)):
        o += f'<path d="M{fx} 262v-90" stroke="#e8e6e0" stroke-width="2.4"/>'
        rh = "".join(f'<path d="M{fx + (c * 5)} {176 + r_ * 6}l2.5-3 2.5 3-2.5 3z" fill="{"#2a6ac8" if (c + r_) % 2 else "#ffffff"}"/>' for c in range(4) for r_ in range(5))
        o += motion(f'<g>{sway(fx, 176, 5, 3 + k * .4, k)}{rh}</g>')
    o += ST.paving(dark, "#c9ba9c", rows=9, col=60, seed=8)
    o += lebkuchen_stall(150, 366, dark) + barrel(712, 396, 1.3, dark) + barrel(690, 400, 1.1, dark)
    tops = ["#2a5a3a", "#f2f0ea", "#5a3a22", "#4a7ac8", "#c83a3a"]
    # drinkers seen from behind at their long table: the table, the drinkers, then their bench
    wood = nightc("#9a6a34", dark)
    for x0, n, y in ((-190, 6, 402), (206, 5, 408)):
        w = n * 32 + 16
        o += f'<path d="M{x0 - 8} {y - 12}h{w + 16}l-8 8h{-w}z" fill="{blend(wood, "#ffffff", .2)}"/><path d="M{x0} {y - 4}h{w}v5h{-w}z" fill="{wood}"/>'
        o += "".join(stein(x0 + 24 + k * 32, y - 8, 1.1) for k in range(n)) + pretzel(x0 + 42, y - 13, .7)
        for k in range(n):
            o += FE.back_person(x0 + 22 + k * 32, y + 24, 42 + (k * 5) % 6, nightc(tops[k % 5], dark), nightc(HAIRS[(k + 1) % 7], dark), SKINS[k % 6], hat="#3a5a3a" if k % 3 == 1 else None)
        o += (f'<path d="M{x0 - 2} {y + 22}h{w + 4}v6h{-w - 4}z" fill="{blend(wood, "#ffffff", .12)}"/><path d="M{x0 - 2} {y + 28}h{w + 4}" stroke="#000" stroke-width="1.4" opacity=".3"/>'
              f'<path d="M{x0 + 14} {y + 28}l-6 18M{x0 + 14} {y + 28}l6 18M{x0 + w - 14} {y + 28}l-6 18M{x0 + w - 14} {y + 28}l6 18" stroke="{nightc("#4a4a50", dark)}" stroke-width="2.4"/>')
    o += f'<path d="M34 366V130" stroke="{nightc("#d8d4c8", dark)}" stroke-width="3.4"/><circle cx="34" cy="129" r="3.4" fill="#d8a83a"/>'
    o += bunting(-360, 150, 34, 136, 18, 20, ["#2a6ac8", "#ffffff"], "#5a5a5a", 11, 5, "tri") + bunting(34, 136, 300, 178, 20, 13, ["#2a6ac8", "#ffffff"], "#5a5a5a", 11, 5, "tri")
    # a beer bench with steins and a giant pretzel
    o += (f'<path d="M412 386h216l8 8H404z" fill="{nightc("#b8803e", dark)}"/><path d="M404 394h232v6H404z" fill="{nightc("#8a5a2a", dark)}"/>'
          f'<path d="M430 400l-9 46M430 400l9 46M610 400l-9 46M610 400l9 46" stroke="{nightc("#4a4a50", dark)}" stroke-width="3.4"/>')
    o += stein(450, 392, 1.6) + stein(472, 392, 1.6) + pretzel(530, 380, 1.4)
    # a waitress in dirndl with an armful of steins, a man in lederhosen raising his
    steins = lambda hr, hl, u: "".join(stein(hr[0] + dx * u, hr[1] + 4 * u, 1.1 * u) for dx in (-6, 0, 6)) + "".join(stein(hl[0] + dx * u, hl[1] + 4 * u, 1.1 * u) for dx in (-6, 0, 6))  # noqa: E731
    o += figure(640, 460, 196, "#f6f2ea", "#2a5a3a", SKINS[0], HAIRS[4], pose=("forward", "forward"), dress=-18, apron="#4a7ac8", hair_style="braids", dark=dark, sleeves="#f6f2ea", hold=steins)
    o += figure(400, 470, 204, "#e8e2d4", "#5a3a22", SKINS[1], HAIRS[2], pose=("raise", "hip"), hat="tyrolean", beard="#5a3a22", hair_style="short", dark=dark,
                hold=lambda hr, hl, u: stein(hr[0], hr[1] + 3 * u, 1.3 * u))
    o += f'<path d="M393 {470 - 80 * 2.04:.0f}v{34 * 2.04:.0f}M407 {470 - 80 * 2.04:.0f}v{34 * 2.04:.0f}" stroke="#5a3a22" stroke-width="3"/>'
    o += SC.veil(dark)
    return svg(o, defs)


# ------------------------------------------------------------------------------- Saint Lucy, Holi
def falu_house(x, base, w, h, dark, seed):
    """A Swedish cottage in Falu red: battens over the boards, white corner boards and window trims,
    a slab of snow on the roof with icicles, a brick chimney that smokes, a porch lamp by the door,
    an advent arch of candles in each window."""
    red, white = nightc("#9c2c23", dark, .3), "#f8f6f0" if not dark else "#b4b8cc"
    snow, blue = ("#fbfcfe", "#cfdaec") if not dark else ("#c8d2e6", "#93a2c4")
    r = random.Random(seed)
    rise = round(w * .42)
    m = x + w / 2
    o = f'<path d="M{x} {base}v{-h}L{F(m)} {base - h - rise}L{x + w} {base - h}v{h}z" fill="{red}"/>'
    o += f'<path d="{"".join(f"M{x + 4 + k * 5} {base}v{-round(h + rise * (1 - abs(2 * (4 + k * 5) / w - 1)))}" for k in range(int((w - 4) / 5)))}" stroke="#000" stroke-width=".8" opacity=".22"/>'
    o += f'<path d="M{x + w} {base}v{-h}h-7v{h}z" fill="#000" opacity=".16"/>'
    cx = x + w * (.7 if seed % 2 else .24)
    cy = base - h - rise * (1 - abs(2 * (cx - x) / w - 1))
    o += f'<path d="M{F(cx - 5)} {F(cy + 4)}v-22h11v22z" fill="{nightc("#a8604a", dark)}"/><path d="M{F(cx - 6)} {F(cy - 18)}h13v-4h-13z" fill="{snow}"/>'
    o += motion("".join(f'<circle cx="{F(cx)}" cy="{F(cy - 28)}" r="4" fill="{"#e8ecf4" if not dark else "#5a6488"}" opacity="0"><animate attributeName="cy" values="{F(cy - 26)};{F(cy - 62)}" dur="6s" begin="-{q * 2}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="opacity" values="0;.5;0" dur="6s" begin="-{q * 2}s" repeatCount="indefinite"/><animate attributeName="r" values="3;9" dur="6s" begin="-{q * 2}s" repeatCount="indefinite"/>'
                            f'</circle>' for q in range(3)))
    # roof: white barge boards under a thick, uneven slab of snow
    o += f'<path d="M{x - 7} {base - h + 6}L{F(m)} {base - h - rise - 2}L{x + w + 7} {base - h + 6}" stroke="{white}" stroke-width="4" fill="none"/>'
    o += (f'<path d="M{x - 10} {base - h + 6}Q{x - 9} {base - h - 2} {x - 2} {base - h - 5}L{F(m - 5)} {base - h - rise - 10}q5-3 10 0L{x + w + 2} {base - h - 5}q8 4 8 11l-6-1L{F(m)} {base - h - rise + 1}L{x - 4} {base - h + 5}z" fill="{snow}"/>'
          f'<path d="M{F(m)} {base - h - rise + 1}L{x + w + 4} {base - h + 5}l5 1q0-5-4-8L{F(m)} {base - h - rise - 5}z" fill="{blue}" opacity=".7"/>')
    ice = "".join(f"M{F(px)} {F(py)}l1 {F(r.uniform(4, 8))} 1-{F(3)}z" for px, py in ((x - 5 + q * 6, base - h + 6 - q * 5.2) for q in range(4)))
    o += f'<path d="{ice}" fill="{snow}"/><path d="M{x + 1} {base}v{-h}M{x + w - 1} {base}v{-h}" stroke="{white}" stroke-width="3.4"/>'
    dx = x + w * (.62 if w < 100 else .44)
    spots = [x + 9] + ([x + w - 29] if w < 100 else [x + w - 31, x + w - 58])
    if w < 100:
        dx = x + w / 2 - 8
    for wx in spots:
        wy = base - h + 12
        o += (f'<path d="M{F(wx - 3)} {wy - 3}h26v33h-26z" fill="{white}"/><path d="M{F(wx)} {wy}h20v26h-20z" fill="{"#ffc861" if dark else "#5d7186"}"/>'
              f'<path d="M{F(wx + 10)} {wy}v26M{F(wx)} {wy + 13}h20" stroke="{white}" stroke-width="1.6"/><path d="M{F(wx + 2)} {wy + 25}q8-15 16 0" stroke="#5a3a1e" stroke-width="1.6" fill="none"/>'
              + f'<path d="{"".join(f"M{F(wx + 3 + q * 2.8)} {F(wy + 21 - math.sin((q + .5) * math.pi / 5) * 8)}v-3" for q in range(5))}" stroke="#fffbe8" stroke-width="1.3"/>'
              f'<path d="M{F(wx - 4)} {wy + 30}h28" stroke="{snow}" stroke-width="3.6" stroke-linecap="round"/>')
    o += (f'<path d="M{F(dx - 2)} {base}v-36h20v36z" fill="{white}"/><path d="M{F(dx + 1)} {base}v-33h14v33z" fill="{nightc("#2f5a4a", dark)}"/>'
        f'<path d="M{F(dx + 3)} {base - 4}v-10h10v10zM{F(dx + 3)} {base - 18}v-11h10v11z" stroke="#000" stroke-width=".8" fill="none" opacity=".35"/>'
          f'<path d="M{F(dx + 8)} {base - 26}m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0" stroke="{nightc("#4a8a4a", dark)}" stroke-width="2.4" fill="none"/><path d="M{F(dx + 6.5)} {base - 22}l1.5-2 1.5 2 .5 3-2-1.5-2 1.500z" fill="#d8242f"/>'
          f'<path d="M{F(dx - 4)} {base - 37}h24" stroke="{snow}" stroke-width="4" stroke-linecap="round"/>')
    return o + f'<path d="M{x - 8} {base + 3}q{w * .2:.0f}-9 {w * .45:.0f}-4t{w * .55 + 16:.0f} 2v4h{-w - 16}z" fill="{snow}"/>'


def white_church(x, base, dark):
    """A whitewashed country church on its rise: a tower with a shingled spire, a nave, lit windows."""
    w, sh = ("#f6f4ee", "#d8dce6") if not dark else ("#8b95b6", "#6a7498")
    slate, snow, glass = nightc("#454b58", dark), "#fbfcfe" if not dark else "#c8d2e6", "#ffc861" if dark else "#5d7186"
    o = (f'<path d="M{x} {base}v-46h84v46z" fill="{w}"/><path d="M{x + 60} {base}v-46h24v46z" fill="{sh}"/><path d="M{x - 2} {base - 44}l12-26h66l12 26z" fill="{slate}"/>'
        f'<path d="M{x} {base - 50}l10-22h66l10 22-6 2-4-6-8 5-9-7-10 6-12-6-11 6-10-6-8 7z" fill="{snow}"/>'
         f'<path d="M{x - 26} {base}v-92h28v92z" fill="{w}"/><path d="M{x - 6} {base}v-92h8v92z" fill="{sh}"/><path d="M{x - 30} {base - 90}l5-14q10-14 13-52q3 38 13 52l5 14z" fill="{slate}"/>'
             f'<path d="M{x - 25} {base - 104}q10-14 13-52q-2 40-6 52z" fill="{snow}" opacity=".85"/>'
         f'<path d="M{x - 12} {base - 156}v-13M{x - 16} {base - 164}h8" stroke="#c8a858" stroke-width="1.8"/><circle cx="{x - 13}" cy="{base - 76}" r="6" fill="{snow}" stroke="{slate}" stroke-width="1.2"/>'
             f'<path d="M{x - 13} {base - 76}v-4M{x - 13} {base - 76}l3 1" stroke="{slate}" stroke-width="1"/>'
         f'<path d="M{x - 17} {base - 46}v-11q4-6 8 0v11z" fill="{glass}"/><path d="M{x - 19} {base}v-20q6-8 12 0v20z" fill="{nightc("#6a4428", dark)}"/>')
    o += "".join(f'<path d="M{x + 14 + k * 20} {base - 10}v-20q5-7 10 0v20z" fill="{glass}"/><path d="M{x + 19 + k * 20} {base - 10}v-23M{x + 14 + k * 20} {base - 21}h10" stroke="{w}" stroke-width="1"/>' for k in range(3))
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
    o += white_church(188, 300, dark)
    for k in range(9):
        x = -340 + k * 112
        if k == 4:
            continue
        o += falu_house(x, 342, 86 + (k * 13) % 24, 58 + (k * 7) % 14, dark, k)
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
    lit, side = ("#fbfdff", "#b9c8e2") if not dark else ("#d6deee", "#8e9dc0")
    for lx in (306, 524, 700):  # snow lanterns: a pyramid of snowballs around a candle
        o += f'<ellipse cx="{lx}" cy="472" rx="22" ry="3.6" fill="{side}" opacity=".7"/><path d="M{lx - 9} 470l9-30 9 30z" fill="{"#ffd27a" if dark else "#ffe9b8"}"/>' + flame(lx, 462, .8, lx % 4)
        o += "".join(f'<circle cx="{F(lx + bx)}" cy="{by}" r="5.6" fill="{side}"/>'
            f'<circle cx="{F(lx + bx - .8)}" cy="{by - .8:.1f}" r="4.7" fill="{lit}"/>' for bx, by in ((-14, 467), (-5, 468), (5, 468), (14, 467), (-10, 458), (10, 458), (-6, 449), (6, 449), (0, 441)))
    o += straw_goat(250, 470, 1.4)
    r = random.Random(14)
    o += "".join(falling('<circle r="1.5" fill="#fff"/>', r.uniform(-50, 720), r.uniform(-40, 40), r.uniform(10, 18), r.uniform(0, 16), False) for _ in range(44))
    o += SC.veil(dark)
    return svg(o, defs)


def gulal_puff(x, y, c, dur, delay, size=26):
    """A handful of powder thrown in the air: a soft, uneven cloud, denser at its heart, that breaks
    into grains at the edge, swells and thins out."""
    r = random.Random(int(x * 3 + y))
    uid = f"gul{x}"
    soft = f'<radialGradient id="{uid}"><stop offset="0" stop-color="{c}" stop-opacity=".62"/><stop offset=".55" stop-color="{c}" stop-opacity=".3"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    lumps = "".join(f'<ellipse cx="{F(r.gauss(0, size * .5))}" cy="{F(r.gauss(0, size * .3))}" rx="{F(r.uniform(.5, .95) * size)}" ry="{F(r.uniform(.4, .75) * size)}" fill="url(#{uid})"/>' for _ in range(9))
    grains = "".join(f"M{F(r.gauss(0, size * .8))} {F(r.gauss(0, size * .55))}h0" for _ in range(70))
    dust = f'<path d="{grains}" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/><path d="{"".join(f"M{F(r.gauss(0, size * .5))} "
        f"{F(r.gauss(0, size * .35))}h0" for _ in range(24))}" stroke="{blend(c, "#ffffff", .5)}" stroke-width="1.3" stroke-linecap="round"/>'
    return soft + motion(f'<g transform="translate({x} {y})"><g><animate attributeName="opacity" values="0;1;0" keyTimes="0;.2;1" dur="{dur}s" begin="-{delay}s" '
        f'repeatCount="indefinite"/><animateTransform attributeName="transform" type="scale" values=".2;1;1.5" keyTimes="0;.3;1" dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/>{lumps}{dust}</g></g>')


def splash(x, y, s, cols, seed):
    r = random.Random(seed)
    return "".join(f'<ellipse cx="{F(x + r.uniform(-6, 6) * s)}" cy="{F(y + r.uniform(-10, 10) * s)}" rx="{F(r.uniform(1.6, 3.4) * s)}" ry="{F(r.uniform(1.2, 2.6) * s)}" fill="{r.choice(cols)}" opacity=".8"/>' for _ in range(9))


def bonfire(x, base, s):
    """The Holika Dahan pyre: a teepee of logs with bark and cut ends, glowing embers, and tongues of
    flame that lick and flicker about the fire's own base (no round glow), sparks rising."""
    o = f'<g transform="translate({F(x)} {F(base)}) scale({F(s)})">'
    o += '<ellipse cx="0" cy="2" rx="40" ry="5" fill="#2a1a10" opacity=".35"/>'
    for dx in (-34, -22, -10, 6, 18, 32):
        o += f'<path d="M{dx} 0L{F(dx * .18)} -46" stroke="#4a2a14" stroke-width="6" stroke-linecap="round"/><path d="M{dx - 1} -2L{F(dx * .18 - 1)} -44" stroke="#7a4a24" stroke-width="1.4"/>'
    o += '<path d="M-38 -6h76" stroke="#5a3418" stroke-width="7" stroke-linecap="round"/><ellipse cx="-38" cy="-6" rx="3.4" ry="3.6" fill="#c8965a"/><ellipse cx="38" cy="-6" rx="3.4" ry="3.6" fill="#c8965a"/>'
    o += '<path d="M-26 -2q26 -10 52 0z" fill="#e8401a"/><path d="M-18 -3q18 -6 36 0z" fill="#ffb01a"/>'
    o += "</g>"
    # the fire as one living silhouette: a rounded body that splits into curling tongues; three nested
    # layers (red-orange, orange-yellow, a pale core) whose outlines morph out of step, so the tips
    # lick, lean and break off as in a real fire, while the base stays on the logs
    def blaze(W, tips, sway):
        def shape(ph):
            pts = [(tx + sway * math.sin(ph + i * 1.9) * (th / 60), th * (1 + .12 * math.sin(ph * 1.3 + i * 2.6))) for i, (tx, th) in enumerate(tips)]
            d = f"M{F(-W)} -8C{F(-W - 3)} -24 {F(pts[0][0] - 10)} {F(-pts[0][1] * .55)} {F(pts[0][0])} {F(-pts[0][1])}"
            for (ax, ah), (bx_, bh) in zip(pts, pts[1:], strict=False):
                vx, vh = (ax + bx_) / 2, min(ah, bh) * .45
                d += (f"C{F(ax + 1)} {F(-ah * .72)} {F(vx - 3)} {F(-vh - 8)} {F(vx)} {F(-vh)}"
                      f"C{F(vx + 3)} {F(-vh - 8)} {F(bx_ - 4)} {F(-bh * .62)} {F(bx_)} {F(-bh)}")
            lx, lh = pts[-1]
            return d + f"C{F(lx + 9)} {F(-lh * .55)} {F(W + 3)} -24 {F(W)} -8Q0 -2 {F(-W)} -8Z"
        return [shape(ph) for ph in (0, 2.1, 4.2, 0)]

    def layer(W, tips, sway, fill, dur, begin):
        v = blaze(W, tips, sway)
        return (f'<path d="{v[0]}" fill="{fill}"><animate attributeName="d" values="{";".join(v)}" dur="{dur}s" begin="-{begin}s" '
                f'repeatCount="indefinite" calcMode="spline" keyTimes="0;.33;.66;1" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1"/></path>')
    flames = (layer(30, ((-20, 56), (-6, 84), (10, 72), (24, 48)), 6, "url(#holifire)", 1.3, 0)
              + layer(21, ((-10, 60), (4, 72), (16, 46)), 5, "url(#holifire2)", 1.05, .4)
              + layer(12, ((-3, 40), (7, 32)), 3, "#fff2b0", .85, .2))
    o += motion(f'<g transform="translate({F(x)} {F(base)}) scale({F(s)})">{flames}</g>')
    o += "".join(motion(f'<circle cx="{F(x + dx * s)}" cy="{F(base - 70 * s)}" r="1.2" fill="#ffd24a"><animate attributeName="cy" values="{F(base - 70 * s)};{F(base - 150 * s)}" dur="{1.6 + k * .4:.1f}s" '
                         f'begin="-{k * .5:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" '
                         f'dur="{1.6 + k * .4:.1f}s" begin="-{k * .5:.1f}s" repeatCount="indefinite"/></circle>') for k, dx in enumerate((-10, 4, 14, -4, 8)))
    return o


def holi(dark):
    defs = (day_sky(dark, "#7ab8ec", "#c0def4", "#fbecd8") + common_defs(dark, "#5a4a5a")
            + '<linearGradient id="holifire" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ff9a1e"/><stop offset=".45" stop-color="#f05a18"/><stop offset="1" stop-color="#c8241a" stop-opacity=".85"/></linearGradient>'
            + '<linearGradient id="holifire2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffe27a"/><stop offset=".5" stop-color="#ffb02a"/><stop offset="1" stop-color="#ff7a1a"/></linearGradient>')
    cols = ["#e8306a", "#f2b11a", "#2a9a4a", "#3a6ae8", "#9a3ac8", "#f06a1a"]
    o = sky() + FE.FLAMES + FE.DIYA
    if dark:
        o += stars(50, 25, "#fff", 160) + '<circle cx="140" cy="80" r="16" fill="#f8f2dc"/>'
    else:
        o += cloud(160, 70, .9, "#ffffff", .9, 0, 90)
    o += ST.paving(dark, "#d8bc98", 358, rows=11, seed=6)
    o += FE.haveli(-120, 360, dark)
    o += FE.haveli(140, 360, dark, clear=((318, 740),))
    r = random.Random(26)
    o += "".join(f'<ellipse cx="{F(r.uniform(-340, 720))}" cy="{F(r.uniform(372, 476))}" rx="{F(r.uniform(4, 16))}" ry="{F(r.uniform(1.6, 4))}" fill="{nightc(r.choice(cols), dark, .3)}" opacity=".55"/>' for _ in range(40))
    o += bunting(-360, 130, 720, 140, 22, 40, ["#f2b11a", "#e8306a", "#2a9a4a", "#f06a1a"], "#5a5a5a", 11, 5, "tri")
    if dark:
        o += bonfire(250, 392, 1)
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
    o += figure(700, 466, 190, "#f8f6f0", "#f2efe6", SKINS[3], HAIRS[0], pose=((-6, -56), (-6, -60)), hair_style="short", beard="#2a1e14", dark=dark, hat="cap",
                hold=lambda hr, hl, u: dhol((hr[0] + hl[0]) / 2, hr[1] - 2 * u, u))
    o += splash(700, 466 - 120, 1.9, cols, 77)
    for k, (hx, hy) in enumerate(((-90, 300), (-40, 290), (170, 296), (230, 304), (320, 300))):
        c = nightc(cols[k % 6], dark, .2)
        o += f'<g transform="translate({hx} {hy}) rotate({(k * 17) % 40 - 20})"><ellipse rx="4" ry="5" fill="{c}"/>' + "".join(f'<rect x="{-3.4 + j * 1.8}" y="-11" '
            f'width="1.4" height="6" rx=".7" fill="{c}"/>' for j in range(4)) + f'<rect x="3" y="-5" width="1.4" height="5" rx=".7" fill="{c}" transform="rotate(40 3 -2)"/></g>'
    def gun(hr, hl, u):
        # a brass pichkari aimed up at a friend's shirt: barrel, plunger and nozzle; the jet of pink
        # water flows from the nozzle, breaks into drops and bursts on the cloth
        ang, ln = -52, 15 * u
        nx = hr[0] + ln * math.cos(math.radians(ang))
        ny = hr[1] + ln * math.sin(math.radians(ang))
        tx, ty = 413, 350
        o = (f'<g transform="translate({F(hr[0])} {F(hr[1])}) rotate({ang})">'
             f'<rect x="{F(-6 * u)}" y="{F(-.5 * u)}" width="{F(6 * u)}" height="{F(1 * u)}" fill="#9a7a3a"/><rect x="{F(-7 * u)}" y="{F(-2.4 * u)}" width="{F(1.4 * u)}" height="{F(4.8 * u)}" rx="{F(.5 * u)}" fill="#8a6a2a"/>'
             f'<rect x="0" y="{F(-2 * u)}" width="{F(11 * u)}" height="{F(4 * u)}" rx="{F(1 * u)}" fill="url(#goldh)"/><path d="M{F(1 * u)} {F(-1.2 * u)}h{F(9 * u)}" stroke="#fff6d0" stroke-width="{F(.5 * u)}" opacity=".7"/>'
             f'<path d="M{F(2.6 * u)} {F(-2 * u)}v{F(4 * u)}M{F(8 * u)} {F(-2 * u)}v{F(4 * u)}" stroke="#8a6a2a" stroke-width="{F(.5 * u)}"/>'
             f'<path d="M{F(11 * u)} {F(-1.4 * u)}L{F(15 * u)} {F(-.4 * u)}V{F(.4 * u)}L{F(11 * u)} {F(1.4 * u)}z" fill="#b08a3a"/></g>')
        jet = f"M{F(nx)} {F(ny)}Q{F(nx + (tx - nx) * .35)} {F(ty - 14)} {F(tx)} {F(ty)}"
        o += f'<path d="M{F(tx - 3)} {F(ty - 1)}q2 -4 5 -1q4 -1 3 3q2 3 -2 4q-2 3 -5 0q-3 -1 -1 -3z" fill="#e8306a" opacity=".85"/>'
        o += f'<path d="{jet}" stroke="#e8306a" stroke-width="{F(1.2 * u)}" fill="none" stroke-linecap="round" opacity=".85"/>'
        o += motion(f'<path d="{jet}" stroke="#ff9ac0" stroke-width="{F(.5 * u)}" fill="none" stroke-linecap="round" stroke-dasharray="3 6">'
                    f'<animate attributeName="stroke-dashoffset" values="18;0" dur=".4s" repeatCount="indefinite"/></path>'
                    + "".join(f'<circle cx="{F(tx + dx)}" cy="{F(ty + dy)}" r="{F(r_)}" fill="#e8306a"><animate attributeName="opacity" values="1;0;1" dur=".5s" begin="-{k * .12:.2f}s" repeatCount="indefinite"/></circle>'
                              for k, (dx, dy, r_) in enumerate(((-4, -5, .9), (3, -6, .7), (5, 2, .8), (-5, 3, .6)))))
        return o
    o += figure(360, 466, 124, "#f8f6f0", "#f2efe6", SKINS[1], HAIRS[2], kind="child", pose=((10, -60), "down"), hair_style="short", dark=dark, hold=gun)
    o += splash(360, 420, 1.2, cols, 9)
    for k, (gx, gy) in enumerate(((606, 176), (512, 206), (694, 188), (442, 192), (560, 128))):  # over their heads, never on a face
        o += gulal_puff(gx, gy, cols[k % 6], 3.2 + k % 3 * .6, k * .9, 30 + k % 2 * 10)
    o += SC.veil(dark)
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


def drape(x, y, w, h, c, dark):
    """A tier of the altar: its top seen from slightly above, a cloth in folds, a scalloped lace hem."""
    c = nightc(c, dark, .3)
    n = round(w / 16)
    st = w / n
    folds = "".join(f"M{F(x + (k + .5) * st)} {y}l{F(-3 + k % 3)} {h}h{5 + k % 3}l{F(-1 - k % 2)} {-h}z" for k in range(n))
    return (f'<path d="M{x} {y}h{w}v{h}h{-w}z" fill="{c}"/><path d="{folds}" fill="#000" opacity=".1"/><path d="M{x + w} {y}v{h}h-16v{-h}z" fill="#000" opacity=".12"/>'
            f'<path d="M{x - 3} {y - 6}h{w + 6}l-3 7h{-w}z" fill="{blend(c, "#ffffff", .3)}"/><path d="M{x} {y + h - 6}h{w}v6{"q" + F(-st / 4) + " 5 " + F(-st / 2) + " 0"}{("q" + F(-st / 4) + " 5 " + F(-st / 2) + " 0") * (2 * n - 1)}z" '
            f'fill="{nightc("#fffaf0", dark, .3)}" opacity=".9"/><path d="{"".join(f"M{F(x + st / 4 + k * st / 2)} {y + h - 1}h0" for k in range(2 * n))}" stroke="{c}" stroke-width="2" stroke-linecap="round"/>')


def day_of_the_dead(dark):
    defs = day_sky(dark, "#5aa8e8", "#a8d4f4", "#f8e4c8", "#0a0a2a", "#24184a", "#4a2a4a") + common_defs(dark, "#4a2a3a")
    cols = ["#e8306a", "#f2b11a", "#2a9a8a", "#3a6ae8", "#9a3ac8", "#f06a1a"]
    o = sky() + FLAMES
    if dark:
        o += stars(60, 17, "#fff", 180)
    else:
        o += cloud(180, 60, .8, "#ffffff", .9, 20, 90)
    # a courtyard: colored plaster walls, an arcade, terracotta tiles
    o += ST.terrace([(108, ST.mexican(108, h, wall, trim, dark, k)) for k, (h, wall, trim) in enumerate(
        ((186, "#e86a8a", "#a83a5a"), (166, "#3a9ac8", "#f2c24a"), (178, "#f2c24a", "#c8503a"), (160, "#e8885a", "#2f7a7a"), (172, "#6ab88a", "#e86a8a")))],
        [0, 1, 2, 3, 4, 0, 3, 1, 2, 4]) + ST.paving(dark, "#c98058", rows=10)
    o += papel_picado(-360, 102, 720, 112, 20, 44, cols)
    # the ofrenda: three tiers draped with cloth, an arch of marigolds, candles, sugar skulls,
    # pan de muerto, framed photographs, a path of marigold petals
    o += drape(520, 210, 150, 42, "#e8306a", dark) + drape(500, 250, 190, 52, "#9a3ac8", dark) + drape(480, 300, 230, 88, "#f2ece0", dark)
    arch = "".join(marigold(595 + 120 * math.cos(a), 300 - 150 * math.sin(a), 5) for a in [math.pi * k / 26 for k in range(27)])
    o += arch
    for (fx, fc) in ((548, "#c8a068"), (595, "#8a6a4a"), (642, "#c8a068")):
        o += f'<rect x="{fx - 12}" y="174" width="24" height="34" fill="{fc}"/><rect x="{fx - 9}" y="177" width="18" height="28" fill="{nightc("#d8d0c4", dark)}"/>'
        o += f'<circle cx="{fx}" cy="186" r="5" fill="{nightc("#8a7a6a", dark)}"/><path d="M{fx - 8} 205q8-14 16 0z" fill="{nightc("#8a7a6a", dark)}"/>'
    o += calavera(530, 246, 1.3, cols[2]) + calavera(660, 246, 1.3, cols[3]) + calavera(595, 296, 1.5, cols[0]) + calavera(520, 296, 1.2, cols[4]) + calavera(670, 296, 1.2, cols[1])
    o += ('<path d="M548 296q0-16 18-16t18 16z" fill="#d8903a"/><path d="M556 286l8-6M570 282l6 4M560 290h12" stroke="#a8641a" '
          'stroke-width="2.4" stroke-linecap="round"/><path d="M616 296q0-14 16-14t16 14z" fill="#d8903a"/><circle cx="632" cy="282" r="3" fill="#b8742a"/>')
    for k, cx_ in enumerate((492, 510, 690, 704, 546, 650, 614)):
        base_y = 388 if k < 4 else 299
        o += candle(cx_, base_y, 16 + k % 3 * 6, "#fbf2e0", k)
    for k in range(18):
        o += marigold(430 + k * 3 + (k % 3) * 6 - k * 6, 470 - k * 4, 3)
    o += "".join(marigold(x, 384, 4) for x in range(486, 706, 14))
    # a woman sets marigolds on the altar, a child holds a candle; monarch butterflies
    flowers = lambda hr, hl, u: "".join(marigold(hr[0] + dx * u, hr[1] - 3 * u + abs(dx) * .3 * u, 2 * u) for dx in (-3, 0, 3))  # noqa: E731
    o += copal(500, 472, dark)
    for (fx, fy, c) in ((506, 248, "#e8306a"), (684, 248, "#f2b11a"), (488, 298, "#9a3ac8"), (702, 298, "#2a9a8a"), (522, 206, "#f06a1a"), (668, 206, "#3a6ae8")):
        o += "".join(f'<ellipse cx="{F(fx + 5 * math.cos(a))}" cy="{F(fy + 5 * math.sin(a))}" rx="4" ry="2.4" transform="rotate({F(math.degrees(a))} {F(fx + 5 * math.cos(a))} '
            f'{F(fy + 5 * math.sin(a))})" fill="{nightc(c, dark, .25)}"/>' for a in [j * math.pi / 3 for j in range(6)]) + f'<circle cx="{fx}" cy="{fy}" r="2.6" fill="#fff6c0"/>'
    for px in (300, 340, 712):
        o += f'<path d="M{px - 10} 470l3-14h14l3 14z" fill="{nightc("#b8643a", dark)}"/>' + "".join(marigold(px - 7 + j * 7, 452 - (j % 2) * 5, 4) for j in range(3))
    o += figure(430, 462, 196, nightc("#2a6a8a", dark, 0), "#2a2a3a", SKINS[2], HAIRS[0], pose=("out", "down"), dress=-8, hair_style="braids", hat="wreath", dark=dark, hold=flowers)
    o += figure(370, 468, 126, "#f2b11a", "#2a2a3a", SKINS[3], HAIRS[0], kind="child", pose=("front", "front"), hair_style="short", dark=dark,
                hold=lambda hr, hl, u: candle((hr[0] + hl[0]) / 2, hr[1] + 1 * u, 8 * u, "#fbf2e0", 3))
    for k in range(3):
        o += butterfly(420 + k * 90, 200 + k * 24, "#f07a1a", 10 + k * 2, k * 2.5, 80)
    o += SC.veil(dark)
    return svg(o, defs)


# ------------------------------------------------------------------------------------- details
def muguet(x, y, s, dark):
    """A clump of lily of the valley: two broad ribbed leaves sheathing an arching stem hung with
    small round white bells with a scalloped rim."""
    g1, g2, g3 = ("#2e7a32", "#4e9a42", "#7ab85a") if not dark else ("#163a1c", "#204a26", "#2e5a32")
    o = (f'<path d="M{F(x - 1 * s)} {F(y)}C{F(x - 9 * s)} {F(y - 12 * s)} {F(x - 9 * s)} {F(y - 30 * s)} {F(x - 3 * s)} {F(y - 40 * s)}C{F(x + 1 * s)} {F(y - 28 * s)} {F(x + 1 * s)} {F(y - 12 * s)} {F(x - 1 * s)} {F(y)}z" fill="{g1}"/>'
         f'<path d="M{F(x - 1 * s)} {F(y)}C{F(x - 5 * s)} {F(y - 14 * s)} {F(x - 5 * s)} {F(y - 28 * s)} {F(x - 3 * s)} {F(y - 39 * s)}" stroke="{g3}" stroke-width="{F(.5 * s)}" fill="none"/>'
         + "".join(f'<path d="M{F(x - (1.6 + k) * s)} {F(y - (8 + k * 7) * s)}q{F(-1.5 * s)} {F(-3 * s)} {F(-1.6 * s)} {F(-6 * s)}" stroke="{g2}" stroke-width="{F(.3 * s)}" fill="none"/>' for k in range(4))
         + f'<path d="M{F(x + 1 * s)} {F(y)}C{F(x + 10 * s)} {F(y - 10 * s)} {F(x + 11 * s)} {F(y - 26 * s)} {F(x + 7 * s)} {F(y - 36 * s)}C{F(x + 3 * s)} {F(y - 24 * s)} {F(x + 2 * s)} {F(y - 10 * s)} {F(x + 1 * s)} {F(y)}z" fill="{g2}"/>'
         f'<path d="M{F(x + 1 * s)} {F(y)}C{F(x + 6 * s)} {F(y - 12 * s)} {F(x + 8 * s)} {F(y - 24 * s)} {F(x + 7 * s)} {F(y - 35 * s)}" stroke="{g3}" stroke-width="{F(.5 * s)}" fill="none"/>'
         f'<path d="M{F(x)} {F(y)}C{F(x + 1 * s)} {F(y - 20 * s)} {F(x + 3 * s)} {F(y - 30 * s)} {F(x + 12 * s)} {F(y - 34 * s)}" stroke="#5a8a3a" stroke-width="{F(.8 * s)}" fill="none"/>')
    for k in range(8):
        t = (k + 1) / 9
        bx = x + 1 * s + 12 * s * t
        by = y - 20 * s - 14 * s * math.sin(t * 2.2) + 2 * s
        rr = (2.3 - k * .17) * s
        o += (f'<path d="M{F(bx)} {F(by - 2.6 * s)}q{F(.4 * s)} {F(1.2 * s)} 0 {F(2.4 * s)}" stroke="#5a8a3a" stroke-width="{F(.35 * s)}" fill="none"/>'
              f'<path d="M{F(bx - rr)} {F(by + rr * .5)}C{F(bx - rr)} {F(by - rr * .9)} {F(bx + rr)} {F(by - rr * .9)} {F(bx + rr)} {F(by + rr * .5)}'
              f'l{F(-rr * .3)} {F(rr * .35)}l{F(-rr * .35)} {F(-rr * .25)}l{F(-rr * .35)} {F(rr * .3)}l{F(-rr * .35)} {F(-rr * .3)}l{F(-rr * .3)} {F(rr * .25)}z" fill="#fbfbf4"/>'
              f'<path d="M{F(bx + rr * .3)} {F(by - rr * .5)}q{F(rr * .6)} {F(rr * .4)} {F(rr * .55)} {F(rr * .9)}" stroke="#c8ccc0" stroke-width="{F(.3 * s)}" fill="none"/>')
    return o


def wildflowers(seed, y0, y1, n, dark, x0=-360, x1=720):
    """Daisies, buttercups and clover heads scattered in the grass."""
    r = random.Random(seed)
    o = []
    for _ in range(n):
        fx, fy = r.uniform(x0, x1), r.uniform(y0, y1)
        kind = r.random()
        sc = .6 + (fy - y0) / (y1 - y0) * .8
        if kind < .5:
            pet = "#fbfbf6" if not dark else "#9aa0b4"
            o.append("".join(f'<ellipse cx="{F(fx + 2.4 * sc * math.cos(a))}" cy="{F(fy + 1.2 * sc * math.sin(a))}" rx="{F(1.5 * sc)}" ry="{F(.7 * sc)}" '
                f'transform="rotate({F(math.degrees(a))} {F(fx + 2.4 * sc * math.cos(a))} {F(fy + 1.2 * sc * math.sin(a))})" fill="{pet}"/>' for a in [k * math.pi / 4 for k in range(8)])
                     + f'<circle cx="{F(fx)}" cy="{F(fy)}" r="{F(1 * sc)}" fill="#f2c41a"/>')
        elif kind < .8:
            o.append(f'<path d="M{F(fx)} {F(fy + 5 * sc)}v{F(-5 * sc)}" stroke="#3a7a2a" stroke-width=".6"/><circle cx="{F(fx)}" cy="{F(fy)}" r="{F(1.6 * sc)}" fill="{"#f6d21a" if not dark else "#7a7030"}"/>')
        else:
            o.append(f'<circle cx="{F(fx)}" cy="{F(fy)}" r="{F(1.8 * sc)}" fill="{"#d878a8" if not dark else "#5a3a50"}"/>')
    return "".join(o)


def chair(x, base, s, c, dark, facing=1):
    """A bistro or dining chair seen from the front, a little to the side."""
    c = nightc(c, dark)
    d = blend(c, "#000000", .3)
    return (f'<path d="M{F(x - 9 * s)} {F(base)}l{F(1 * s)} {F(-24 * s)}M{F(x + 9 * s)} {F(base)}l{F(-1 * s)} {F(-24 * s)}" stroke="{d}" stroke-width="{F(2 * s)}"/>'
            f'<path d="M{F(x - 10 * s)} {F(base - 24 * s)}h{F(20 * s)}l{F(-1 * s)} {F(4 * s)}h{F(-18 * s)}z" fill="{c}"/>'
            f'<path d="M{F(x - 8 * s)} {F(base - 24 * s)}v{F(-24 * s)}q{F(8 * s)} {F(-4 * s)} {F(16 * s)} 0v{F(24 * s)}" stroke="{c}" stroke-width="{F(2.2 * s)}" fill="none"/>'
            + "".join(f'<path d="M{F(x - 8 * s)} {F(base - (32 + k * 7) * s)}h{F(16 * s)}" stroke="{c}" stroke-width="{F(1.6 * s)}"/>' for k in range(2)))


def pendant_lamp(x, y0, y1, dark, c="#2a5a4a"):
    c = nightc(c, dark, .2)
    o = (f'<path d="M{x} {y0}V{y1}" stroke="#2a2a2a" stroke-width="1"/><path d="M{x - 22} {y1 + 18}q22-26 44 0z" fill="{c}"/>'
         f'<path d="M{x - 22} {y1 + 18}q22-26 44 0" stroke="{blend(c, "#ffffff", .3)}" stroke-width="1" fill="none"/><path d="M{x - 6} {y1 + 18}q6 6 12 0z" fill="{"#fff6d0" if dark else "#f4f0e6"}"/>')
    if dark:
        o += (f'<linearGradient id="lampbeam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe2a0" stop-opacity=".22"/><stop offset="1" stop-color="#ffe2a0" stop-opacity="0"/></linearGradient>'
              f'<path d="M{x - 20} {y1 + 18}L{x - 90} {y1 + 150}H{x + 90}L{x + 20} {y1 + 18}z" fill="url(#lampbeam)"/>')
    return o


def dog(x, base, s, coat, dark, facing=1):
    """A sitting dog seen from the side: haunches, chest, a head with a muzzle and a floppy ear."""
    c = nightc(coat, dark)
    d, l_ = blend(c, "#000000", .3), blend(c, "#ffffff", .25)
    f = facing
    return (f'<g transform="translate({F(x)} {F(base)}) scale({F(f * s)} {F(s)})">'
            '<ellipse cx="2" cy="1" rx="16" ry="2.4" fill="#000" opacity=".15"/>'
            f'<path d="M8 0c4-2 6-10 2-16c-3-4-9-4-12-1l-6 6c-2-6-2-12 0-16l-4-1c-3 6-2 14 0 20l-2 7z" fill="{c}"/>'
            f'<path d="M-12-6c-2-8 0-14 2-18" stroke="{l_}" stroke-width="1.4" fill="none" opacity=".6"/>'
            f'<path d="M-10 0v-8M-6 0v-6" stroke="{d}" stroke-width="2.4"/><path d="M-12 0h4M-8 0h4" stroke="{d}" stroke-width="2"/>'
            f'<path d="M-14-26c-2-6 2-10 7-9c4 1 5 5 3 8l5 2c2 1 1 4-1 4l-7 0c-3 2-6 1-7-5z" fill="{c}"/>'
            f'<path d="M-12-32c-3 2-4 8-2 11c2-1 3-5 2-11z" fill="{d}"/><circle cx="-6" cy="-28" r=".9" fill="#1a1410"/><circle cx="1" cy="-24" r="1" fill="#1a1410"/>'
            f'<path d="M12-4q8-2 9-8" stroke="{c}" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>')


def duck(x, y, s, dark, kind="drake", bob=0.0):
    """A mallard afloat, facing right: "drake", "hen" or "duckling"; it bobs on its own ripples."""
    N = lambda c: nightc(c, dark)  # noqa: E731
    body, wing, head, tail = {"drake": ("#b9b2a4", "#8a8274", "#1f6b45", "#2a2a2a"), "hen": ("#a57f52", "#7d5c38", "#94703f", "#7d5c38"),
                              "duckling": ("#e8c860", "#c9a03c", "#e8c860", "#c9a03c")}[kind]
    o = (f'<path d="M-10-3.400q-3-1.600-4-4q5 .6 8 1.400z" fill="{N(tail)}"/>'
         f'<path d="M-11-3.500Q-6-7.500 1-6.500Q4-6 5.500-8L10-7Q11.500-2 8 .8H-7Q-10.500-.6-11-3.500z" fill="{N(body)}"/>')
    if kind == "drake":
        o += f'<path d="M4.500-7.500L10-6.500Q11.500-2 8 .8H3Q6.500-3 4.500-7.500z" fill="{N("#6e4430")}"/>'
    o += (f'<path d="M-9-4Q-4-7.200 2-5Q3-1.500-2-1.200Q-7-1-9-4z" fill="{N(wing)}"/>'
          f'<path d="M4.600-7Q5.500-10 5-12Q5-15.500 8.300-15.500T11.600-12.200Q11.600-9.800 10-7z" fill="{N(head)}"/>')
    if kind == "drake":
        o += f'<path d="M4.900-8.600L10.600-7.900" stroke="{N("#f4f0e6")}" stroke-width="1.200"/>'
    o += (f'<path d="M11.200-13.200L15.600-11.800Q15.600-10.600 11.400-10.900z" fill="{N("#e8a82a")}"/><circle cx="9.300" cy="-12.900" r=".7" fill="#111"/>')
    return (f'<g transform="translate({F(x)} {F(y)}) scale({F(s)})"><path d="M-30 3.500L-9 .8H9M-24 .2L-10 .2M11 1.600h5" stroke="#fff" stroke-width=".8" stroke-linecap="round" fill="none" opacity=".4"/>'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 .9;0 0" dur="2.4s" begin="-{F(bob)}s" repeatCount="indefinite"/>{o}</g></g>')


def swim(family, y, rest, dur, length, left=False):
    """Ducks swimming across the whole lake at a steady speed, from beyond one edge to beyond the other."""
    a, b = -390, 745 + length
    if left:
        a, b = 745, -390 - length
    k = (rest - a) / (b - a)
    flip = f'<g transform="scale(-1 1)">{family}</g>' if left else family
    return motion(f'<g transform="translate({rest} {y})"><animateTransform attributeName="transform" type="translate" values="{a} {y};{b} {y}" dur="{dur}s" begin="-{F(k * dur)}s" repeatCount="indefinite"/>{flip}</g>')


def parasol(x, base, c, dark):
    c = nightc(c, dark)
    return (f'<path d="M{x} {base}v-60" stroke="#6a5a4a" stroke-width="1.6"/><path d="M{x - 30} {base - 54}q30-20 60 0z" fill="{c}"/>'
            + "".join(f'<path d="M{x} {base - 66}L{x + k * 15} {base - 54}" stroke="{blend(c, "#000000", .25)}" stroke-width=".7"/>' for k in (-2, -1, 1, 2))
            + f'<path d="M{x - 30} {base - 54}' + "".join("q3.75 4 7.5 0" for _ in range(8)) + f'" fill="{blend(c, "#000000", .15)}"/>')


def bistro_table(x, base, dark):
    m = nightc("#3a3a3a", dark)
    return (f'<path d="M{x} {base}v-26M{x - 8} {base}h16" stroke="{m}" stroke-width="1.8"/><ellipse cx="{x}" cy="{base - 26}" rx="12" ry="3" fill="{nightc("#c8c0b0", dark)}"/>'
            f'<path d="M{x - 4} {base - 27}v-6h3v6zM{x + 3} {base - 27}l-1-5h4l-1 5z" fill="#fff" opacity=".7"/>')


def bicycle(x, base, s, c, dark):
    c = nightc(c, dark)
    w = 9 * s
    return (f'<circle cx="{F(x - 12 * s)}" cy="{F(base - w)}" r="{F(w)}" fill="none" stroke="#2a2a2a" stroke-width="{F(1.2 * s)}"/><circle cx="{F(x + 12 * s)}" cy="{F(base - w)}" r="{F(w)}" fill="none" stroke="#2a2a2a" stroke-width="{F(1.2 * s)}"/>'
            f'<path d="M{F(x - 12 * s)} {F(base - w)}L{F(x - 2 * s)} {F(base - w - 12 * s)}H{F(x + 9 * s)}L{F(x + 12 * s)} {F(base - w)}M{F(x - 2 * s)} '
            f'{F(base - w - 12 * s)}L{F(x + 1 * s)} {F(base - w)}L{F(x + 9 * s)} {F(base - w - 12 * s)}" stroke="{c}" stroke-width="{F(1.4 * s)}" fill="none"/>'
            f'<path d="M{F(x - 4 * s)} {F(base - w - 15 * s)}h{F(5 * s)}M{F(x + 9 * s)} {F(base - w - 12 * s)}l{F(1 * s)} {F(-5 * s)}h{F(3 * s)}" stroke="#2a2a2a" stroke-width="{F(1.2 * s)}"/>')


def barrel(x, base, s, dark):
    w = nightc("#8a5a2a", dark)
    return (f'<path d="M{F(x - 10 * s)} {F(base)}q{F(-3 * s)} {F(-14 * s)} 0 {F(-28 * s)}h{F(20 * s)}q{F(3 * s)} {F(14 * s)} 0 {F(28 * s)}z" fill="{w}"/>'
            + "".join(f'<path d="M{F(x - 11.4 * s)} {F(base - k * s)}h{F(22.8 * s)}" stroke="#3a3a3a" stroke-width="{F(1.6 * s)}"/>' for k in (4, 24))
            + "".join(f'<path d="M{F(x + k * 4 * s)} {F(base)}q{F(k * .8 * s)} {F(-14 * s)} 0 {F(-28 * s)}" stroke="#000" stroke-width="{F(.5 * s)}" opacity=".25" fill="none"/>' for k in (-2, -1, 0, 1, 2))
            + f'<ellipse cx="{F(x)}" cy="{F(base - 28 * s)}" rx="{F(10 * s)}" ry="{F(2.4 * s)}" fill="{blend(w, "#000000", .2)}"/>')


def lebkuchen_stall(x, base, dark):
    """A stall of gingerbread hearts on ribbons, under a striped awning."""
    o = f'<rect x="{x}" y="{base - 46}" width="90" height="46" fill="{nightc("#a8743a", dark)}"/>'
    o += f'<path d="M{x - 6} {base - 90}h102l-6 16h-90z" fill="{nightc("#f4f2ea", dark)}"/>' + "".join(f'<path d="M{x - 6 + k * 17} {base - 90}h8.5l-1 16h-8.5z" fill="{nightc("#c83a3a", dark)}"/>' for k in range(6))
    o += f'<path d="M{x + 2} {base - 74}v28M{x + 88} {base - 74}v28" stroke="{nightc("#6a4420", dark)}" stroke-width="3"/>'
    for k in range(5):
        hx = x + 12 + k * 17
        o += f'<path d="M{hx} {base - 74}v6" stroke="#c8202a" stroke-width=".8"/><path d="{SC.heart(hx, base - 62, 7)}" fill="#8a4a1a"/><path d="M{hx - 4} {base - 63}h8" stroke="#fff" stroke-width=".8"/>'
        o += f'<path d="{SC.heart(hx, base - 62, 5.4)}" fill="none" stroke="#fbf2e0" stroke-width=".6" stroke-dasharray="1 .7"/>'
    return o


def cornucopia(x, base, dark):
    o = f'<path d="M{x} {base}q-30-4-40-26q20 10 40 6z" fill="{nightc("#b8843a", dark)}"/>' + "".join(f'<path d="M{x - 6 - k * 6} {base - 2 - k}q2-5 0-10" stroke="#7a5420" stroke-width=".8" fill="none"/>' for k in range(5))
    for (dx, dy, c, rr) in ((6, -6, "#e88a2a", 6), (14, -2, "#c8202a", 4), (10, -12, "#6a2a8a", 3), (18, -9, "#d8b03a", 4), (4, -14, "#4a8a3a", 3)):
        o += f'<circle cx="{x + dx}" cy="{base + dy}" r="{rr}" fill="{nightc(c, dark)}"/><circle cx="{x + dx - 1}" cy="{base + dy - 1}" r="{rr * .35:.1f}" fill="#fff" opacity=".3"/>'
    return o


def copal(x, base, dark):
    """A popoxcomitl, the clay incense burner of the ofrenda: a footed bowl with incised bands and
    glowing embers of copal, three wisps of smoke curling up from it and thinning as they rise."""
    clay, clay_d = nightc("#b8643a", dark), nightc("#7a3a1e", dark)
    o = (f'<ellipse cx="{x}" cy="{base + 1}" rx="13" ry="2.4" fill="#000" opacity=".2"/><path d="M{x - 7} {base}l2-8h10l2 8z" fill="{clay_d}"/>'
         f'<path d="M{x - 13} {base - 8}q0 -12 13 -13q13 1 13 13z" fill="{clay}"/><path d="M{x - 12} {base - 13}h24M{x - 11} {base - 16}h22" stroke="{clay_d}" stroke-width=".8"/>'
         + "".join(f'<path d="M{x - 10 + k * 4} {base - 13}l2 -3 2 3" stroke="#e8c890" stroke-width=".6" fill="none"/>' for k in range(6))
         + f'<ellipse cx="{x}" cy="{base - 20}" rx="12" ry="2.6" fill="{clay_d}"/><ellipse cx="{x}" cy="{base - 20.4}" rx="9" ry="1.8" fill="#e8501a"/>'
         f'<circle cx="{x - 3}" cy="{base - 20.6}" r="1.4" fill="#ffd24a"/><circle cx="{x + 3}" cy="{base - 20.2}" r="1" fill="#ffb02a"/>')
    o += ('<linearGradient id="copalsmoke" x1="0" y1="0" x2="0" y2="-100" gradientUnits="userSpaceOnUse">'
          '<stop offset="0" stop-color="#f2eee6" stop-opacity=".75"/><stop offset="1" stop-color="#f2eee6" stop-opacity="0"/></linearGradient>')
    wisps = "".join(f'<path d="M{dx} 0c{-4 + k * 2} -12 {6 - k} -20 {1 + k} -32s{-7 + k} -22 {-1 + k * 2} -40s{6 - k} -18 {2 - k} -28" stroke="url(#copalsmoke)" stroke-width="{2.6 - k * .6:.1f}" fill="none" stroke-linecap="round"/>'
                    for k, dx in enumerate((0, -3, 3)))
    o += motion(f'<g transform="translate({x} {base - 22})"><g><animateTransform attributeName="transform" type="skewX" values="0;7;-5;0" dur="6s" repeatCount="indefinite"/>{wisps}</g></g>')
    return o


def straw_goat(x, base, s):
    """A Yule goat of straw tied with red ribbons."""
    st = "#e2c27a"
    return (f'<path d="M{F(x - 14 * s)} {F(base)}l{F(2 * s)} {F(-14 * s)}M{F(x - 6 * s)} {F(base)}l{F(1 * s)} {F(-14 * s)}M{F(x + 6 * s)} '
        f'{F(base)}l{F(-1 * s)} {F(-14 * s)}M{F(x + 14 * s)} {F(base)}l{F(-2 * s)} {F(-14 * s)}" stroke="{st}" stroke-width="{F(3 * s)}"/>'
            f'<path d="M{F(x - 14 * s)} {F(base - 14 * s)}h{F(28 * s)}l{F(4 * s)} {F(-6 * s)}h{F(-34 * s)}z" fill="{st}"/>'
            f'<path d="M{F(x + 16 * s)} {F(base - 20 * s)}l{F(4 * s)} {F(-14 * s)}l{F(6 * s)} {F(2 * s)}l{F(-2 * s)} {F(6 * s)}z" fill="{st}"/>'
            f'<path d="M{F(x + 20 * s)} {F(base - 34 * s)}q{F(-6 * s)} {F(-10 * s)} {F(-12 * s)} {F(-6 * s)}M{F(x + 22 * s)} {F(base - 34 * s)}q{F(-2 * s)} {F(-12 * s)} {F(-8 * s)} {F(-10 * s)}" stroke="{st}" stroke-width="{F(2 * s)}" fill="none"/>'
            + "".join(f'<path d="M{F(x + dx * s)} {F(base - dy * s)}h{F(3 * s)}" stroke="#c8202a" stroke-width="{F(2.6 * s)}"/>' for dx, dy in ((-15, 14), (-7, 14), (5, 14), (13, 14), (18, 24)))
            + "".join(f'<path d="M{F(x + k * 4 * s)} {F(base - 19 * s)}v{F(4 * s)}" stroke="#b8943a" stroke-width="{F(.5 * s)}"/>' for k in range(-3, 4)))


def dhol(hx, hy, u):
    return (f'<g transform="rotate(-6 {F(hx)} {F(hy)})"><rect x="{F(hx - 14 * u)}" y="{F(hy - 4 * u)}" width="{F(22 * u)}" height="{F(10 * u)}" rx="{F(4 * u)}" fill="#c8641e"/>'
            f'<ellipse cx="{F(hx - 14 * u)}" cy="{F(hy + 1 * u)}" rx="{F(2 * u)}" ry="{F(5 * u)}" fill="#f2e6c8"/><ellipse cx="{F(hx + 8 * u)}" cy="{F(hy + 1 * u)}" rx="{F(2 * u)}" ry="{F(5 * u)}" fill="#f2e6c8"/>'
            + "".join(f'<path d="M{F(hx - 13 * u + k * 3 * u)} {F(hy - 4 * u)}l{F(1.5 * u)} {F(10 * u)}" stroke="#8a2a2a" stroke-width="{F(.4 * u)}"/>' for k in range(7))
            + "</g>")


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

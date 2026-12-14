"""Scenery of the holiday themes taken from Spook's set: Lunar New Year, Diwali, Ramadan and Eid,
Hanukkah, King's Day (Koningsdag), Pride and Wedding.

Built on the helpers of scenery.py (clouds, trees, stars, layers): every moving part is wrapped in
`motion()`, so the animated themes stack a small moving layer over the still landscape, and the
Lite themes get everything still. Scenes span X0 = -360 to 720 like the others; their subject sits
right of the cards (x 450..715) and on the ground band.
"""

from __future__ import annotations

import math
import random

import scenery as SC

# --------------------------------------------------------------------------------------------- common
lin, rad, cloud, stars, tree, treeline, grass, conifer, blend = SC.lin, SC.rad, SC.cloud, SC.stars, SC.tree, SC.treeline, SC.grass, SC.conifer, SC._blend


svg, motion, big = SC.svg, SC.motion, SC.big


def F(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def sky(id_="sky"):
    return f'<rect x="-360" y="0" width="1080" height="480" fill="url(#{id_})"/>'


def ridge(y, amp, n, seed, fill, x0=-380, x1=740, op=1):
    r = random.Random(seed)
    pts = [(x0 + (x1 - x0) * i / n, y + r.uniform(-amp, amp)) for i in range(n + 1)]
    d = f"M{x0} 480L{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for (ax, ay), (bx, by) in zip(pts, pts[1:], strict=False):
        d += f"Q{ax + (bx - ax) / 2:.0f} {ay:.0f} {bx:.0f} {by:.0f}"
    return f'<path d="{d}L{x1} 480Z" fill="{big(fill) if op == 1 else fill}" opacity="{op}"/>'


def haze(y0, y1, color, op):
    """A band of mist: a vertical gradient strip (no round glow)."""
    gid = f"hz{int(y0)}{int(y1)}{color[1:]}"
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{color}" stop-opacity="{op}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
            f'<rect x="-360" y="{y0}" width="1080" height="{y1 - y0}" fill="url(#{gid})"/>')


def sway(cx, cy, deg, dur, delay=0):
    return (f'<animateTransform attributeName="transform" type="rotate" values="{-deg} {F(cx)} {F(cy)};{deg} {F(cx)} {F(cy)};{-deg} {F(cx)} {F(cy)}" '
            f'dur="{dur:.1f}s" begin="-{delay:.1f}s" repeatCount="indefinite"/>')


def falling(shape, x, dx, dur, delay, spin=True):
    return SC.falling(shape, x, dx, dur, delay, spin)


def curve_pts(x0, y0, x1, y1, sag, n):
    out = []
    for i in range(n):
        t = (i + .5) / n
        out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t), t))
    return out


def cord(x0, y0, x1, y1, sag, color, w=1.0):
    return f'<path d="M{F(x0)} {F(y0)}Q{F((x0 + x1) / 2)} {F((y0 + y1) / 2 + sag * 2)} {F(x1)} {F(y1)}" stroke="{color}" stroke-width="{w}" fill="none"/>'


def bunting(x0, y0, x1, y1, sag, n, colors, cordc, size=14, dur=5.5, shape="tri"):
    out = cord(x0, y0, x1, y1, sag, cordc, 1.1)
    for i, (x, y, _t) in enumerate(curve_pts(x0, y0, x1, y1, sag, n)):
        c = colors[i % len(colors)]
        if shape == "tri":
            d = f"M{F(x - size / 2)} {F(y)}h{F(size)}l{F(-size / 2)} {F(size * 1.3)}z"
            sh = f"M{F(x)} {F(y)}h{F(size / 2)}l{F(-size / 2)} {F(size * 1.3)}z"
        else:  # swallow-tail pennant
            d = f"M{F(x - size / 2)} {F(y)}h{F(size)}v{F(size * 1.2)}l{F(-size / 2)} {F(-size * .35)}l{F(-size / 2)} {F(size * .35)}z"
            sh = f"M{F(x)} {F(y)}h{F(size / 2)}v{F(size * 1.2)}l{F(-size / 2)} {F(-size * .35)}z"
        out += motion(f'<g><path d="{d}" fill="{c}"/><path d="{sh}" fill="#000" opacity=".12"/>'
                f'<path d="M{F(x - size / 2)} {F(y + 1.2)}h{F(size)}" stroke="#fff" stroke-width=".7" opacity=".35"/>'
                f'{sway(x, y, 5, dur + i % 3 * .45, i * .35)}</g>')
    return out


def fairy(x0, y0, x1, y1, sag, n, cordc, bulbs, on, size=1.0):
    """A string of small bulbs. Lit bulbs are brighter and twinkle — no round halo."""
    out = cord(x0, y0, x1, y1, sag, cordc, .8)
    for i, (x, y, _t) in enumerate(curve_pts(x0, y0, x1, y1, sag, n)):
        c = bulbs[i % len(bulbs)]
        s = size
        tw = (f'<animate attributeName="opacity" values="1;.55;1" dur="{2 + i % 4 * .6:.1f}s" begin="-{i * .37 % 3:.1f}s" repeatCount="indefinite"/>' if on else "")
        out += (f'<path d="M{F(x)} {F(y)}v{F(2.4 * s)}" stroke="{cordc}" stroke-width="{F(1.6 * s)}"/>'
                + (motion if on else str)(f'<path d="M{F(x)} {F(y + 2 * s)}c{F(-2.6 * s)} {F(2 * s)} {F(-2.6 * s)} {F(5.8 * s)} 0 {F(6.8 * s)}c{F(2.6 * s)} {F(-1 * s)} {F(2.6 * s)} {F(-4.8 * s)} 0 {F(-6.8 * s)}z"'
                    f' fill="{c}" opacity="{1 if on else .75}">{tw}</path>')
                +
                f'<path d="M{F(x - .9 * s)} {F(y + 4 * s)}v{F(2 * s)}" stroke="#fff" stroke-width="{F(.7 * s)}" opacity=".6"/>')
    return out


# Flames are drawn once as symbols (four flicker rates) and placed with <use>: a scene holds dozens
# of lamps and candles. The symbols live in the motion layer, like the flames placed from them.
FLAMES = motion("<defs>" + "".join(
    f'<symbol id="fl{k}" overflow="visible"><g>'
    f'<animateTransform attributeName="transform" type="skewX" values="0;5;-4;2;0" dur="{1.1 + k * .23:.2f}s" repeatCount="indefinite"/>'
    '<path d="M0 0c-3.2-2.6-1.6-7.4.6-10.6c2.4 3.4 3.4 7.8-.6 10.6z" fill="#ffb02e"/>'
    '<path d="M.1-.8c-1.5-1.5-.6-3.8.5-5.4c1.1 1.8 1.4 3.9-.5 5.4z" fill="#fff3b0"/></g></symbol>' for k in range(4)) + "</defs>")


def flame(x, y, s, i=0, *_colors):
    """A small flickering flame standing on (x, y), flickering about its own base (needs FLAMES)."""
    return motion(f'<use href="#fl{i % 4}" transform="translate({F(x)} {F(y)}) scale({F(s)})"/>')


SKINS = ["#f3d0ae", "#e0ae84", "#c4875a", "#9a6038", "#6e4226", "#f0c49a"]
HAIRS = ["#1a1410", "#3a2416", "#6a3a1a", "#b0702a", "#d8b060", "#2a2a2a", "#8a8a8a"]


def person(x, foot, h, top, legs, skin, hair, arm="down", dress=False, flag=None, hair_style="short",
           shoes="#2a2220", accent=None, facing=0, hold=None):
    """A standing figure, shaded from the left: head with eyes, ears, hair; collar; sleeves with
    hands; trousers with a centre crease or a skirt; shoes. `arm`: down / up / wave / both."""
    s = h / 60
    hy = foot - 52 * s
    o = []
    # legs / skirt
    if dress:
        o.append(f'<path d="M{F(x - 6 * s)} {F(foot - 38 * s)}h{F(12 * s)}l{F(7 * s)} {F(33 * s)}q{F(-13 * s)} {F(3 * s)} {F(-26 * s)} 0z" fill="{top}"/>')
        o.append(f'<path d="M{F(x - 3 * s)} {F(foot - 38 * s)}l{F(-5 * s)} {F(34 * s)}M{F(x + 3 * s)} {F(foot - 38 * s)}l{F(2 * s)} {F(34 * s)}" stroke="#000" stroke-width="{F(.6 * s)}" opacity=".15"/>')
        o.append(f'<path d="M{F(x - 3.2 * s)} {F(foot - 6 * s)}v{F(5 * s)}M{F(x + 3.2 * s)} {F(foot - 6 * s)}v{F(5 * s)}" stroke="{skin}" stroke-width="{F(2.2 * s)}"/>')
    else:
        o.append(f'<path d="M{F(x - 5 * s)} {F(foot - 23 * s)}l{F(-.6 * s)} {F(22 * s)}h{F(4.6 * s)}l{F(1 * s)} {F(-16 * s)}l{F(1 * s)} {F(16 * s)}h{F(4.6 * s)}l{F(-.6 * s)} {F(-22 * s)}z" fill="{legs}"/>')
        o.append(f'<path d="M{F(x - 3.3 * s)} {F(foot - 18 * s)}v{F(16 * s)}M{F(x + 3.3 * s)} {F(foot - 18 * s)}v{F(16 * s)}" stroke="#000" stroke-width="{F(.5 * s)}" opacity=".2"/>')
    o.append(f'<path d="M{F(x - 6.4 * s)} {F(foot - 1.5 * s)}h{F(5.4 * s)}v{F(1.5 * s)}h{F(-6.4 * s)}zM{F(x + 1 * s)} {F(foot - 1.5 * s)}h{F(5.4 * s)}l{F(1 * s)} {F(1.5 * s)}h{F(-6.4 * s)}z" fill="{shoes}"/>')
    # torso
    if not dress:
        o.append(f'<path d="M{F(x - 7.5 * s)} {F(foot - 40 * s)}q{F(7.5 * s)} {F(-3 * s)} {F(15 * s)} 0l{F(.6 * s)} {F(18 * s)}h{F(-16.2 * s)}z" fill="{top}"/>')
    else:
        o.append(f'<path d="M{F(x - 6.5 * s)} {F(foot - 40 * s)}q{F(6.5 * s)} {F(-3 * s)} {F(13 * s)} 0l{F(-.5 * s)} {F(4 * s)}h{F(-12 * s)}z" fill="{top}"/>')
    o.append(f'<path d="M{F(x - 7.5 * s)} {F(foot - 40 * s)}l{F(-.6 * s)} {F(18 * s)}h{F(4 * s)}q{F(-1 * s)} {F(-9 * s)} {F(.6 * s)} {F(-18.6 * s)}z" fill="#000" opacity=".13"/>')
    if accent:
        o.append(f'<path d="M{F(x - 2.6 * s)} {F(foot - 41 * s)}l{F(2.6 * s)} {F(5 * s)}l{F(2.6 * s)} {F(-5 * s)}" fill="{accent}"/>')
    else:
        o.append(f'<path d="M{F(x - 2.6 * s)} {F(foot - 41.5 * s)}q{F(2.6 * s)} {F(3 * s)} {F(5.2 * s)} 0" stroke="#000" stroke-width="{F(.6 * s)}" fill="none" opacity=".25"/>')
    # arms + hands
    sh_l, sh_r = (x - 7 * s, foot - 38.5 * s), (x + 7 * s, foot - 38.5 * s)

    def arm_to(sx, sy, ex, ey):
        o.append(f'<path d="M{F(sx)} {F(sy)}L{F(ex)} {F(ey)}" stroke="{top}" stroke-width="{F(3.6 * s)}" stroke-linecap="round"/>')
        o.append(f'<circle cx="{F(ex)}" cy="{F(ey)}" r="{F(1.8 * s)}" fill="{skin}"/>')

    hand_r = None
    if arm in ("up", "both"):
        hand_r = (x + 12 * s, foot - 54 * s)
        arm_to(*sh_r, *hand_r)
    elif arm == "wave":
        hand_r = (x + 15 * s, foot - 47 * s)
        arm_to(*sh_r, *hand_r)
    else:
        arm_to(*sh_r, x + 9.5 * s, foot - 22 * s)
    if arm == "both":
        arm_to(*sh_l, x - 12 * s, foot - 54 * s)
    else:
        arm_to(*sh_l, x - 9.5 * s, foot - 22 * s)
    if flag and hand_r:
        fx, fy = hand_r
        o.append(f'<path d="M{F(fx)} {F(fy + 3 * s)}v{F(-17 * s)}" stroke="#7a6a5a" stroke-width="{F(.9 * s)}"/>')
        band = 9 * s / len(flag)
        for i, c in enumerate(flag):
            o.append(f'<rect x="{F(fx)}" y="{F(fy - 14 * s + i * band)}" width="{F(13 * s)}" height="{F(band + .3)}" fill="{c}"/>')
    if hold and hand_r:
        o.append(hold(*hand_r, s))
    # neck, head, ears, face, hair
    o.append(f'<rect x="{F(x - 1.6 * s)}" y="{F(hy + 4.5 * s)}" width="{F(3.2 * s)}" height="{F(4.5 * s)}" fill="{skin}"/>')
    o.append(f'<path d="M{F(x - 1.6 * s)} {F(hy + 6 * s)}h{F(3.2 * s)}" stroke="#000" stroke-width="{F(1.2 * s)}" opacity=".12"/>')
    o.append(f'<ellipse cx="{F(x - 5 * s)}" cy="{F(hy + .6 * s)}" rx="{F(1 * s)}" ry="{F(1.5 * s)}" fill="{skin}"/><ellipse cx="{F(x + 5 * s)}" cy="{F(hy + .6 * s)}" rx="{F(1 * s)}" ry="{F(1.5 * s)}" fill="{skin}"/>')
    o.append(f'<ellipse cx="{F(x)}" cy="{F(hy)}" rx="{F(5 * s)}" ry="{F(6 * s)}" fill="{skin}"/>')
    o.append(f'<path d="M{F(x - 5 * s)} {F(hy)}q0 {F(6 * s)} {F(5 * s)} {F(6 * s)}q{F(-3.4 * s)} {F(-1.6 * s)} {F(-5 * s)} {F(-6 * s)}z" fill="#000" opacity=".1"/>')
    if facing == 0:
        o.append(f'<circle cx="{F(x - 1.9 * s)}" cy="{F(hy + .4 * s)}" r="{F(.62 * s)}" fill="#2a1a14"/><circle cx="{F(x + 1.9 * s)}" cy="{F(hy + .4 * s)}" r="{F(.62 * s)}" fill="#2a1a14"/>')
        o.append(f'<path d="M{F(x - 1.4 * s)} {F(hy + 3.2 * s)}q{F(1.4 * s)} {F(1 * s)} {F(2.8 * s)} 0" stroke="#8a3a2a" stroke-width="{F(.5 * s)}" fill="none"/>')
        o.append(f'<ellipse cx="{F(x - 3 * s)}" cy="{F(hy + 2 * s)}" rx="{F(1 * s)}" ry="{F(.6 * s)}" fill="#e06a5a" opacity=".25"/>')
    if hair_style == "long":
        o.append(f'<path d="M{F(x - 5.6 * s)} {F(hy + 1 * s)}q0-{F(8.6 * s)} {F(5.6 * s)}-{F(8.6 * s)}t{F(5.6 * s)} {F(8 * s)}l{F(.8 * s)} {F(9 * s)}q{F(-2 * s)} {F(1 * s)} {F(-2.6 * s)} {F(-1 * s)}'
                 f'l{F(-.4 * s)} {F(-7 * s)}q{F(-3 * s)} {F(-3 * s)} {F(-7 * s)} {F(-2 * s)}'
                 f'l{F(-.6 * s)} {F(9 * s)}q{F(-1.6 * s)} {F(1 * s)} {F(-2.6 * s)} {F(.6 * s)}z"'
            f' fill="{hair}"/>')
    elif hair_style == "bun":
        o.append(f'<circle cx="{F(x)}" cy="{F(hy - 7 * s)}" r="{F(2.6 * s)}" fill="{hair}"/>')
        o.append(f'<path d="M{F(x - 5.4 * s)} {F(hy + .5 * s)}q0-{F(8 * s)} {F(5.4 * s)}-{F(8 * s)}t{F(5.4 * s)} {F(7 * s)}q{F(-4 * s)} {F(-4 * s)} {F(-10.8 * s)} {F(1 * s)}z" fill="{hair}"/>')
    elif hair_style == "cap":
        o.append(f'<path d="M{F(x - 5.6 * s)} {F(hy - 1 * s)}q0-{F(7 * s)} {F(5.6 * s)}-{F(7 * s)}t{F(5.6 * s)} {F(7 * s)}h{F(3 * s)}v{F(1.2 * s)}h{F(-14.2 * s)}z" fill="{accent or hair}"/>')
    else:
        o.append(f'<path d="M{F(x - 5.4 * s)} {F(hy + 1 * s)}q0-{F(8 * s)} {F(5.4 * s)}-{F(8 * s)}t{F(5.4 * s)} {F(7 * s)}q{F(-5 * s)} {F(-4.4 * s)} {F(-10.8 * s)} {F(1 * s)}z" fill="{hair}"/>')
    o.append(f'<path d="M{F(x - 3 * s)} {F(hy - 6 * s)}q{F(2 * s)} {F(-1.4 * s)} {F(4 * s)} {F(-.6 * s)}" stroke="#fff" stroke-width="{F(.6 * s)}" fill="none" opacity=".25"/>')
    return "".join(o)


def back_person(x, foot, h, top, hair, skin, hat=None):
    """A spectator seen from behind (head and shoulders), for crowds in the foreground."""
    s = h / 30
    o = (f'<path d="M{F(x - 11 * s)} {F(foot)}q0-{F(16 * s)} {F(11 * s)}-{F(17 * s)}q{F(11 * s)} {F(1 * s)} {F(11 * s)} {F(17 * s)}z" fill="{top}"/>'
         f'<path d="M{F(x - 11 * s)} {F(foot)}q0-{F(16 * s)} {F(11 * s)}-{F(17 * s)}q{F(-6 * s)} {F(4 * s)} {F(-7 * s)} {F(17 * s)}z" fill="#000" opacity=".15"/>'
         f'<rect x="{F(x - 2 * s)}" y="{F(foot - 20 * s)}" width="{F(4 * s)}" height="{F(4 * s)}" fill="{skin}"/>'
         f'<ellipse cx="{F(x)}" cy="{F(foot - 24 * s)}" rx="{F(5.6 * s)}" ry="{F(6.4 * s)}" fill="{hair}"/>'
         f'<path d="M{F(x - 3 * s)} {F(foot - 29 * s)}q{F(3 * s)} {F(-2 * s)} {F(5 * s)} {F(.5 * s)}" stroke="#fff" stroke-width="{F(.7 * s)}" fill="none" opacity=".2"/>')
    if hat:
        o += f'<path d="M{F(x - 6 * s)} {F(foot - 26 * s)}q{F(6 * s)} {F(-11 * s)} {F(12 * s)} 0z" fill="{hat}"/>'
    return o


def brick_texture(x, y, w, h, color, op=.25, bw=9, bh=4, seed=0):
    """Mortar courses and staggered joints over a wall."""
    r = random.Random(seed)
    d = ""
    rows = int(h // bh)
    for k in range(rows + 1):
        yy = y + k * bh
        d += f"M{round(x)} {round(yy)}h{round(w)}"
        if k % 3 == 0:  # a few head joints, enough to read as brick
            jx = x + (k % 2) * bw / 2
            while jx < x + w:
                if k < rows:
                    d += f"M{round(jx)} {round(yy)}v{round(bh)}"
                jx += bw
    spots = "".join(f"M{round(x + r.uniform(0, w - bw))} {round(y + r.randrange(rows) * bh)}h{bw - 1}v{bh - 1}h{1 - bw}z" for _ in range(int(w * h / 900)))
    return f'<path d="{d}" stroke="{color}" stroke-width=".5" opacity="{op}" fill="none"/><path d="{spots}" fill="#000" opacity=".07"/>'


def window(x, y, w, h, frame, glass, lit, curtain=None, bars=(1, 1), sill=True, arch=False, seed=0):
    """A sash window: glass (lit or with a reflection), curtains, then frame, glazing bars and sill
    in a single stroked path."""
    x, y, w, h = round(x), round(y), round(w), round(h)
    t = y + (w // 2 if arch else 0)
    shape = f"M{x} {t}" + (f"a{w / 2:g} {w / 2:g} 0 0 1 {w} 0" if arch else f"h{w}") + f"V{y + h}H{x}z"
    o = f'<path d="{shape}" fill="{"url(#litgrad)" if lit else glass}"/>'
    if not lit:
        o += f'<path d="M{F(x + w * .15)} {y + h}L{F(x + w * .75)} {t}h{F(w * .2)}L{F(x + w * .38)} {y + h}z" fill="#fff" opacity=".18"/>'
    if curtain:
        o += f'<path d="M{x} {t}q{F(w * .3)} {F(h * .3)} {F(w * .18)} {y + h - t}H{x}zM{x + w} {t}q{F(-w * .3)} {F(h * .3)} {F(-w * .18)} {y + h - t}H{x + w}z" fill="{curtain}" opacity=".9"/>'
    nx, ny = bars
    d = shape + "".join(f"M{F(x + w * i / (nx + 1))} {t + (2 if arch else 0)}V{y + h}" for i in range(1, nx + 1))
    d += "".join(f"M{x} {F(y + h * j / (ny + 1))}h{w}" for j in range(1, ny + 1))
    o += f'<path d="{d}" fill="none" stroke="{frame}" stroke-width="1.4"/>'
    if sill:
        o += f'<path d="M{x - 2} {y + h + 1}h{w + 4}" stroke="{frame}" stroke-width="2.4"/>'
    return o


def litgrad():
    return lin("litgrad", [(0, "#fff1c4"), (.7, "#ffb84a"), (1, "#e08a2a")])


def cobbles(y0, y1, x0, x1, base, line, seed, rows=10):
    """Paving in perspective: rows get taller towards the viewer, each stone a little lighter or
    darker (five tones, one path each)."""
    r = random.Random(seed)
    tones = [blend(base, "#ffffff", .1), blend(base, "#ffffff", .05), base, blend(base, "#000000", .06), blend(base, "#000000", .12)]
    paths = {c: [] for c in tones}
    joints = []
    y, k = y0, 0
    while y < y1:
        hh = 3 + k * 1.6
        w = hh * 2.4
        x = x0 - r.uniform(0, w)
        while x < x1:
            ww = w * r.uniform(.8, 1.2)
            paths[r.choice(tones)].append(f"M{round(x + .6)} {round(y + .6)}h{round(ww - 1.2)}v{round(hh - 1.2)}h{-round(ww - 1.2)}z")
            x += ww
        joints.append(f"M{x0} {round(y)}H{x1}")
        y += hh
        k += 1
    o = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{big(line)}"/>'
    o += "".join(f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in paths.items() if d)
    return o


def tassel(x, y, s, col):
    return "".join(f'<path d="M{F(x + dx * s)} {F(y)}q{F(dx * .3 * s)} {F(5 * s)} {F(dx * .6 * s)} {F(10 * s)}" stroke="{col}" stroke-width="{F(.7 * s)}" fill="none"/>' for dx in (-2, -1, 0, 1, 2))


# --------------------------------------------------------------------------------------------- s_lunar
def lantern(x, y, s, dark, i):
    body = "url(#lanlit)" if dark else "url(#landay)"
    rib = "#8e0e1c" if not dark else "#b6321a"
    gold = "#d4a63a"
    g = (f'<path d="M{F(x)} {F(y - 13 * s)}v{F(-12 * s)}" stroke="#3a2a20" stroke-width=".8"/>'
         f'<path d="M{F(x - 7 * s)} {F(y - 14 * s)}h{F(14 * s)}l{F(-1.4 * s)} {F(3.4 * s)}h{F(-11.2 * s)}z" fill="{gold}"/>'
         f'<path d="M{F(x - 7 * s)} {F(y - 14 * s)}h{F(14 * s)}" stroke="#a07a20" stroke-width="{F(.6 * s)}"/>'
         f'<ellipse cx="{F(x)}" cy="{F(y)}" rx="{F(14 * s)}" ry="{F(11.5 * s)}" fill="{body}"/>'
         + "".join(f'<path d="M{F(x + k * 3.4 * s)} {F(y - 11 * s)}q{F(k * 2.4 * s)} {F(11 * s)} 0 {F(22 * s)}" stroke="{rib}" stroke-width="{F(.6 * s)}" fill="none" opacity=".75"/>' for k in (-3, -2, -1, 0, 1, 2, 3))
         + f'<path d="M{F(x - 13 * s)} {F(y)}h{F(26 * s)}" stroke="{gold}" stroke-width="{F(.8 * s)}" opacity=".7"/>'
         f'<path d="M{F(x - 4 * s)} {F(y - 4 * s)}h{F(8 * s)}v{F(8 * s)}h{F(-8 * s)}z" fill="none" stroke="{gold}" stroke-width="{F(.9 * s)}" transform="rotate(45 {F(x)} {F(y)})"/>'
         f'<path d="M{F(x - 10 * s)} {F(y - 6 * s)}q{F(-2.4 * s)} {F(6 * s)} 0 {F(12 * s)}" stroke="#fff" stroke-width="{F(1.4 * s)}" fill="none" opacity="{.15 if dark else .35}"/>'
         f'<path d="M{F(x - 5.6 * s)} {F(y + 10.6 * s)}h{F(11.2 * s)}l{F(1.4 * s)} {F(3.4 * s)}h{F(-14 * s)}z" fill="{gold}"/>'
         f'<circle cx="{F(x)}" cy="{F(y + 15.6 * s)}" r="{F(1.4 * s)}" fill="{gold}"/>'
         + tassel(x, y + 16.4 * s, s, "#e0b84a"))
    return motion(f"<g>{sway(x, y - 25 * s, 3, 4.6 + i % 3 * .5, i * .4)}{g}</g>")


def roof(cx, y, w, h, c, dark):
    roofc, tiles, ridgec, gold = c
    d = (f"M{F(cx - w / 2 - 16)} {F(y + h - 11)}Q{F(cx - w / 2)} {F(y + h + 1)} {F(cx - w / 2 + 10)} {F(y + h)}H{F(cx + w / 2 - 10)}"
         f"Q{F(cx + w / 2)} {F(y + h + 1)} {F(cx + w / 2 + 16)} {F(y + h - 11)}Q{F(cx + w * .3)} {F(y + h * .5)} {F(cx + w * .2)} {F(y)}H{F(cx - w * .2)}"
         f"Q{F(cx - w * .3)} {F(y + h * .5)} {F(cx - w / 2 - 16)} {F(y + h - 11)}Z")
    o = f'<path d="{d}" fill="{roofc}"/>'
    # tile rows (convex/concave alternating), each ending in a round end-cap along the eave
    n = int(w / 5)
    for k in range(n + 1):
        t = k / n
        xt = cx - w * .2 + t * w * .4
        xb = cx - w / 2 + 8 + t * (w - 16)
        o += f'<path d="M{F(xt)} {F(y + 1)}Q{F((xt + xb) / 2 + (xb - xt) * .15)} {F(y + h * .55)} {F(xb)} {F(y + h - 1)}" stroke="{tiles}" stroke-width="{1.4 if k % 2 else .7}" fill="none" opacity=".75"/>'
        if k % 2:
            o += f'<circle cx="{F(xb)}" cy="{F(y + h)}" r="1.3" fill="{gold}" opacity=".8"/>'
    o += f'<path d="{d}" fill="url(#roofshade)"/>'
    o += f'<path d="M{F(cx - w * .2 - 2)} {F(y)}H{F(cx + w * .2 + 2)}" stroke="{ridgec}" stroke-width="3.2" stroke-linecap="round"/>'
    for sx in (-1, 1):
        ex = cx + sx * (w / 2 + 16)
        o += (f'<path d="M{F(cx + sx * w * .2)} {F(y)}Q{F(cx + sx * w * .3)} {F(y + h * .5)} {F(ex)} {F(y + h - 11)}" stroke="{ridgec}" stroke-width="2.2" fill="none"/>'
              f'<path d="M{F(ex)} {F(y + h - 11)}q{F(sx * 4)} -3 {F(sx * 3)} -9q{F(sx * 2)} 3 {F(sx * 1)} 6" stroke="{ridgec}" stroke-width="2" fill="none" stroke-linecap="round"/>'
              f'<path d="M{F(cx + sx * w * .2)} {F(y - 1)}q{F(sx * 2)} -8 {F(sx * 6)} -9q-1 5 {F(-sx * 2)} 9z" fill="{ridgec}"/>')
        # wind bell at the eave tip
        o += motion(f'<g>{sway(ex, y + h - 10, 6, 2.6)}<path d="M{F(ex)} {F(y + h - 10)}v5" stroke="{gold}" stroke-width=".6"/><path d="M{F(ex - 2)} {F(y + h - 2)}q2-5 4 0z" fill="{gold}"/></g>')
    return o


def pagoda(cx, base, dark):
    C = ("#20403f", "#122a29", "#162f2e", "#d4a63a") if not dark else ("#142a2a", "#0a1a1a", "#0e2020", "#b08a2e")
    wall, wall2, pillar = ("#b3202e", "#981826", "#6e0f1a") if not dark else ("#7a1420", "#66101a", "#420a12")
    gold = C[3]
    win = "#2a1410" if not dark else "#ffc861"
    o = ""
    # stone platform with steps and balustrade
    stone, stone2 = ("#a89c8e", "#8c8074") if not dark else ("#3e3834", "#2e2a27")
    o += f'<path d="M{cx - 92} {base}h184v14h-184z" fill="{stone}"/><path d="M{cx - 92} {base}h184" stroke="#fff" stroke-width="1" opacity=".3"/>'
    for k in range(4):
        o += f'<rect x="{cx - 26 - k * 4}" y="{base + 14 + k * 4}" width="{52 + k * 8}" height="4" fill="{stone if k % 2 else stone2}"/>'
    for k in range(23):
        o += f'<rect x="{cx - 90 + k * 8}" y="{base - 8}" width="2.4" height="8" fill="{stone2}"/>'
    o += f'<path d="M{cx - 92} {base - 9}h184" stroke="{stone}" stroke-width="2.4"/>'
    # guardian lions on plinths either side of the stairs
    for sx in (-1, 1):
        lx = cx + sx * 40
        o += (f'<rect x="{lx - 7}" y="{base + 2}" width="14" height="12" fill="{stone2}"/>'
              f'<path d="M{lx - 6} {base + 2}q-1-10 3-13q-2-6 3-8q5 0 6 5q3 2 0 8l1 8z" fill="{stone}"/>'
              f'<circle cx="{lx}" cy="{base - 16}" r="3.4" fill="{stone}"/><path d="M{lx - 2} {base - 17}h4" stroke="{stone2}" stroke-width=".8"/>')
    tiers = [(124, 58, 36), (100, 44, 32), (78, 34, 28)]
    y = base - 8
    for k, (w, bh, rh) in enumerate(tiers):
        y -= bh
        o += f'<rect x="{cx - w / 2 + 6}" y="{y}" width="{w - 12}" height="{bh}" fill="{wall}"/>'
        o += f'<rect x="{cx - w / 2 + 6}" y="{y}" width="{w - 12}" height="{bh}" fill="url(#wallshade)"/>'
        cols = 5 if k == 0 else 4
        bay = (w - 12) / cols
        for c in range(cols + 1):
            px = cx - w / 2 + 6 + c * bay
            o += f'<rect x="{F(px - 2.4)}" y="{y}" width="4.8" height="{bh}" fill="{pillar}"/><rect x="{F(px - 2.4)}" y="{y}" width="1.4" height="{bh}" fill="#fff" opacity=".12"/>'
        for c in range(cols):
            px = cx - w / 2 + 6 + c * bay + 5
            ww = bay - 10
            hh = bh - 16
            if k == 0 and c == cols // 2:
                # double door with gold studs and a plaque above
                o += f'<rect x="{F(px)}" y="{y + 10}" width="{F(ww)}" height="{bh - 10}" fill="#7a1018"/>'
                o += f'<path d="M{F(px + ww / 2)} {y + 10}v{bh - 10}" stroke="#4a0a10" stroke-width="1"/>'
                for a in range(5):
                    for b in range(2):
                        o += f'<circle cx="{F(px + 4 + b * (ww / 2) + (ww / 2 - 8) * 0)}" cy="{y + 16 + a * 8}" r="1" fill="{gold}"/><circle cx="{F(px + ww / 2 - 4 + b * (ww / 2))}" cy="{y + 16 + a * 8}" r="1" fill="{gold}"/>'
                o += f'<rect x="{F(px + 2)}" y="{y + 2}" width="{F(ww - 4)}" height="7" fill="#1a2a5a" stroke="{gold}" stroke-width=".8"/>'
                o += "".join(f'<rect x="{F(px + 5 + m * (ww - 10) / 4)}" y="{y + 4}" width="2.4" height="3" fill="{gold}"/>' for m in range(4))
                continue
            o += f'<rect x="{F(px)}" y="{y + 8}" width="{F(ww)}" height="{hh}" fill="{win}" opacity="{.85 if dark else .9}"/>'
            # lattice
            lat = ""
            for m in range(1, 4):
                lat += f"M{F(px + ww * m / 4)} {y + 8}v{hh}"
            for m in range(1, 5):
                lat += f"M{F(px)} {F(y + 8 + hh * m / 5)}h{F(ww)}"
            o += f'<path d="{lat}" stroke="{gold}" stroke-width=".7" opacity=".9"/><rect x="{F(px)}" y="{y + 8}" width="{F(ww)}" height="{hh}" fill="none" stroke="{gold}" stroke-width="1.2"/>'
        # balcony railing in front of the upper tiers
        if k > 0:
            o += f'<path d="M{cx - w / 2 - 2} {y + bh - 9}h{w + 4}M{cx - w / 2 - 2} {y + bh}h{w + 4}" stroke="{pillar}" stroke-width="1.6"/>'
            o += "".join(f'<path d="M{F(cx - w / 2 + m * (w + 4) / 16)} {y + bh - 9}v9" stroke="{pillar}" stroke-width="1"/>' for m in range(17))
        # bracket sets (dougong) under the eaves
        y -= 6
        o += f'<rect x="{cx - w / 2 + 2}" y="{y}" width="{w - 4}" height="6" fill="{C[2]}"/>'
        for m in range(int(w / 9)):
            bx = cx - w / 2 + 6 + m * 9
            o += f'<path d="M{F(bx)} {y + 6}h5v-2h-5zM{F(bx + 1)} {y + 3}h3v-2h-3z" fill="{gold}" opacity=".85"/>'
            o += f'<path d="M{F(bx - 1)} {y + 1}h7" stroke="#3aa08a" stroke-width="1" opacity=".7"/>'
        y -= rh
        o += roof(cx, y, w + 24, rh, C, dark)
    # finial: stacked rings and a gourd
    o += f'<path d="M{cx} {y}v-34" stroke="{gold}" stroke-width="2.6"/>'
    o += "".join(f'<ellipse cx="{cx}" cy="{y - 6 - m * 5}" rx="{6.4 - m * .8}" ry="1.6" fill="{gold}"/>' for m in range(5))
    o += f'<circle cx="{cx}" cy="{y - 36}" r="3.6" fill="{gold}"/><circle cx="{cx}" cy="{y - 42}" r="2.4" fill="{gold}"/>'
    # couplets on the pillars beside the door, firecracker strings at the lowest eave
    o += f'<rect x="{cx - 34}" y="{base - 62}" width="7" height="48" fill="#d8202a"/><rect x="{cx + 27}" y="{base - 62}" width="7" height="48" fill="#d8202a"/>'
    o += "".join(f'<path d="M{cx - 32.5 + sx * 61} {base - 58 + m * 9}h4M{cx - 31 + sx * 61} {base - 59 + m * 9}v4" stroke="{gold}" stroke-width=".9"/>' for sx in (0, 1) for m in range(5))
    for fx in (cx - 70, cx + 70):
        o += f'<g><path d="M{fx} {base - 72}v56" stroke="#7a5a2a" stroke-width=".8"/>'
        for j in range(12):
            o += f'<rect x="{fx - 3.6 + (j % 2) * 3.6}" y="{base - 68 + j * 4.6}" width="3.4" height="4.2" rx=".9" fill="#d42a2a"/><path d="M{fx - 3.6 + (j % 2) * 3.6} {base - 66 + j * 4.6}h3.4" stroke="{gold}" stroke-width=".5"/>'
        o += f'<path d="M{fx - 3} {base - 12}q3 4 6 0" stroke="{gold}" stroke-width="1" fill="none"/></g>'
    return o


def far_roof(cx, y, w, h, c, trim):
    """A distant curved roof: the same silhouette as roof(), without tiles or bells."""
    d = (f"M{round(cx - w / 2 - 12)} {round(y + h - 8)}Q{round(cx - w / 2)} {round(y + h)} {round(cx - w / 2 + 8)} {round(y + h)}H{round(cx + w / 2 - 8)}"
         f"Q{round(cx + w / 2)} {round(y + h)} {round(cx + w / 2 + 12)} {round(y + h - 8)}Q{round(cx + w * .3)} {round(y + h * .5)} {round(cx + w * .2)} {y}H{round(cx - w * .2)}"
         f"Q{round(cx - w * .3)} {round(y + h * .5)} {round(cx - w / 2 - 12)} {round(y + h - 8)}Z")
    return f'<path d="{d}" fill="{c}"/><path d="M{round(cx - w / 2 + 6)} {y + h}H{round(cx + w / 2 - 6)}" stroke="{trim}" stroke-width="1.4"/>'


def far_houses(dark):
    o = ""
    r = random.Random(4)
    wall = "#a8968a" if not dark else "#24141c"
    wall2 = "#8f7e74" if not dark else "#1c1016"
    roofc = ("#5a4c4a", "#3e3432", "#4a3e3c", "#9a7a3a") if not dark else ("#140b12", "#0a050a", "#100810", "#6a4a2a")
    for k in range(13):
        x = -40 + k * 54
        top = 286 + (k % 3) * 5
        o += f'<rect x="{x - 22}" y="{top + 12}" width="44" height="{330 - top - 12}" fill="{wall if k % 2 else wall2}"/>'
        o += far_roof(x, top, 44, 14, roofc[0], roofc[3])
        # door with red couplets, a lantern pair at the eave
        o += f'<rect x="{x - 6}" y="{316}" width="12" height="14" fill="{"#5a2a20" if not dark else "#2a0e0e"}"/>'
        o += f'<rect x="{x - 10}" y="314" width="3" height="16" fill="#c8202c"/><rect x="{x + 7}" y="314" width="3" height="16" fill="#c8202c"/>'
        if dark or r.random() < .5:
            o += (f'<rect x="{x - 18}" y="{top + 18}" width="8" height="7" fill="{"#ffb54a" if dark else "#5a4a44"}"/>'
                  f'<rect x="{x + 10}" y="{top + 18}" width="8" height="7" fill="{"#ffb54a" if dark and k % 2 else "#5a4a44" if not dark else "#3a1a1a"}"/>')
        for sx in (-14, 14):
            o += f'<path d="M{x + sx} {top + 14}v3" stroke="#3a2a20" stroke-width=".5"/><ellipse cx="{x + sx}" cy="{top + 20}" rx="3" ry="2.6" fill="{"#ff6a3a" if dark else "#c8202c"}"/>'
    return o


def dragon(dark):
    xs = list(range(306, 661, 14))

    def by(x, ph):
        return 398 - 17 * math.sin((x - 306) / 44 + ph)

    def path(ph, dy=0):
        return "M" + " L".join(f"{x} {by(x, ph) + dy:.1f}" for x in xs)

    def anim(dy=0):
        return f'<animate attributeName="d" values="{";".join(path(p, dy) for p in (0, 2.1, 4.2, 6.283))}" dur="4.4s" repeatCount="indefinite"/>'

    red, red2, gold, belly, fringe = ("#c8202c", "#9a121e", "#e8b33c", "#f4d27a", "#3aa06a") if not dark else ("#b11c28", "#7e0e18", "#d9a233", "#e8c46a", "#2e8a5a")
    o = ""
    skins = SKINS
    for k in range(7):
        x = 330 + k * 50
        o += f'<path d="M{x} {by(x, 0) + 8:.0f}V444" stroke="#6a4a30" stroke-width="1.8"/>'
        o += person(x - 3, 470, 36, "#f2c230" if k % 2 else "#e04a2a", "#1f1f2a", skins[k % 5], HAIRS[k % 3], arm="both",
                    accent="#1f1f2a", shoes="#111")
    # fringe below the body; the body ripples (motion layer), head, tail and pearl bob with it
    body = f'<path d="{path(0, 10)}" stroke="{fringe}" stroke-width="7" stroke-dasharray="1.4 1.6" fill="none">{anim(10)}</path>'
    body += f'<path d="{path(0)}" stroke="{red}" stroke-width="22" fill="none" stroke-linecap="round">{anim()}</path>'
    body += f'<path d="{path(0, -4)}" stroke="#fff" stroke-width="3" fill="none" opacity=".14">{anim(-4)}</path>'
    body += f'<path d="{path(0)}" stroke="{red2}" stroke-width="18" stroke-dasharray="2.6 3.4" fill="none" opacity=".55">{anim()}</path>'
    body += f'<path d="{path(0, 2)}" stroke="{gold}" stroke-width="12" stroke-dasharray="1.2 4.8" stroke-dashoffset="2" fill="none" opacity=".55">{anim(2)}</path>'
    body += f'<path d="{path(0, 8)}" stroke="{belly}" stroke-width="4" fill="none">{anim(8)}</path>'
    body += f'<path d="{path(0, -11)}" stroke="{gold}" stroke-width="5" stroke-dasharray="2 5" fill="none">{anim(-11)}</path>'
    # tail
    body += f'<path d="M656 390q18-6 26-22q-2 14 4 20q-14 0-30 10z" fill="{gold}"><animateTransform attributeName="transform" type="rotate" values="-6 656 396;8 656 396;-6 656 396" dur="4.4s" repeatCount="indefinite"/></path>'
    # head (leader's pole), with mane, horns, whiskers and an open jaw
    hx, hy = 300, 394
    head = (f'<path d="M{hx + 14} {hy - 16}q-14-12-30-6q-12 4-20 12l-4 7 16 1-13 9q8 5 20 4q14-2 24-10z" fill="{red}"/>'
            f'<path d="M{hx - 40} {hy - 3}l16 1-13 9" fill="#fff" opacity=".9"/>'
            f'<path d="M{hx - 38} {hy - 3}l2 3 2-3 2 3 2-3 2 3 2-3" stroke="#fff" stroke-width=".8" fill="none"/>'
            f'<path d="M{hx - 40} {hy - 3}q-4-6 2-10q6-3 10 0" fill="{gold}"/>'
            f'<circle cx="{hx - 36}" cy="{hy - 10}" r="1.4" fill="#2a1010"/>'
            f'<ellipse cx="{hx - 13}" cy="{hy - 12}" rx="4.2" ry="3.2" fill="#fff"/><circle cx="{hx - 13.6}" cy="{hy - 12}" r="2" fill="#1a1010"/><circle cx="{hx - 14.4}" cy="{hy - 13}" r=".7" fill="#fff"/>'
            f'<path d="M{hx - 19} {hy - 17}q6-5 12-1" stroke="#1a1010" stroke-width="1.4" fill="none"/>'
            f'<path d="M{hx - 2} {hy - 18}q4-16 18-22M{hx + 6} {hy - 15}q8-12 20-12" stroke="{gold}" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
            f'<path d="M{hx - 30} {hy + 8}q-10 8-6 20M{hx - 24} {hy + 10}q-4 10 2 16M{hx - 36} {hy}q-14 2-20 12" stroke="{belly}" stroke-width="1.6" fill="none"/>'
            f'<path d="M{hx + 6} {hy - 18}q8 6 6 20q4-6 10-6q-2 8 2 14q-10 0-18-8z" fill="{fringe}"/>'
            f'<path d="M{hx + 2} {hy - 20}q2 10 10 16M{hx + 8} {hy - 12}q4 6 8 8" stroke="{belly}" stroke-width="1" fill="none"/>'
            f'<path d="M{hx - 12} {hy + 4}q8 6 18 2" stroke="{gold}" stroke-width="2" fill="none"/>')
    body += f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="4.4s" repeatCount="indefinite"/>{head}</g>'
    o += motion(body)
    o += f'<path d="M{hx} {hy + 12}V444" stroke="#6a4a30" stroke-width="1.8"/>' + person(hx, 470, 36, "#e04a2a", "#1f1f2a", SKINS[2], HAIRS[0], arm="both", accent="#1f1f2a", shoes="#111")
    # the pearl on its pole, held by the leader in front
    px = 238
    o += motion(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-4 -10;0 0" dur="2.2s" repeatCount="indefinite"/>'
          f'<path d="M{px + 8} 432L{px} 380" stroke="#6a4a30" stroke-width="1.6"/>'
          f'<circle cx="{px}" cy="374" r="9" fill="url(#pearl)"/>'
          + "".join(f'<path d="M{px} 374m{F(9 * math.cos(a))} {F(9 * math.sin(a))}l{F(5 * math.cos(a))} {F(5 * math.sin(a))}" stroke="#e8602a" stroke-width="2" stroke-linecap="round"/>' for a in [k * math.pi / 5 for k in range(10)])
          + "</g>")
    o += person(px + 12, 470, 38, "#f2c230", "#1f1f2a", SKINS[0], HAIRS[0], arm="up", accent="#c8202c", shoes="#111")
    return o


def plum(dark):
    bark = "#3b2a22" if not dark else "#1a1210"
    o = ""
    limbs = [("M740 18Q690 30 650 34Q600 40 560 64", 4.4), ("M650 34q-12 18-36 26", 2.4), ("M612 38q-14-14-36-12", 2.2),
             ("M700 26q-6 26 8 44", 2.4), ("M590 50q-10 14-6 28", 1.6), ("M676 30q10-10 24-10", 1.6), ("M560 64q-16 4-22 16", 1.4)]
    for d, w in limbs:
        o += f'<path d="{d}" stroke="{bark}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
        o += f'<path d="{d}" stroke="#fff" stroke-width="{w * .25:.1f}" fill="none" opacity=".12" transform="translate(-.6 -.8)"/>'
    r = random.Random(7)
    pts = [(560, 64), (540, 80), (566, 26), (606, 62), (614, 58), (622, 40), (650, 36), (708, 70), (700, 46), (584, 30), (640, 52), (686, 32), (700, 20),
           (588, 74), (598, 52), (664, 34), (672, 26)]
    pet, pet2, mid = ("#f6b2c6", "#ec8fae", "#f9d97a") if not dark else ("#e08aa6", "#c46888", "#e8c060")
    for x, y in pts:
        if r.random() < .25:
            o += f'<ellipse cx="{x}" cy="{y}" rx="2" ry="2.6" fill="{pet2}"/>'
            continue
        a0 = r.random() * 6.28
        for k in range(5):
            a = a0 + k * 2 * math.pi / 5
            px, py = x + 3.4 * math.cos(a), y + 3.4 * math.sin(a)
            o += f'<ellipse cx="{F(px)}" cy="{F(py)}" rx="3.1" ry="2.5" fill="{pet if k % 2 else pet2}" transform="rotate({math.degrees(a):.0f} {F(px)} {F(py)})"/>'
        o += f'<circle cx="{x}" cy="{y}" r="1.6" fill="{mid}"/>' + "".join(f'<path d="M{x} {y}l{F(3.4 * math.cos(a0 + k))} {F(3.4 * math.sin(a0 + k))}" stroke="#c8902a" stroke-width=".4"/>' for k in range(6))
    return o


def lunar(dark):
    defs = lin("sky", [(0, "#f6e9d6"), (.5, "#f3d6b8"), (1, "#eec29c")] if not dark else [(0, "#0e0816"), (.5, "#24101e"), (1, "#45181e")])
    defs += lin("landay", [(0, "#9a0e1c"), (.45, "#e8403a"), (.55, "#f05a44"), (1, "#9a0e1c")], 1, 0)
    defs += lin("lanlit", [(0, "#b8281a"), (.4, "#ff9a40"), (.5, "#ffd07a"), (.6, "#ff9a40"), (1, "#b8281a")], 1, 0)
    defs += '<linearGradient id="roofshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient>'
    defs += ('<linearGradient id="wallshade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".22"/><stop offset=".3"'
        ' stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".08"/></linearGradient>')
    defs += '<radialGradient id="pearl" cx=".35" cy=".35"><stop offset="0" stop-color="#fff6d8"/><stop offset=".6" stop-color="#f3c14a"/><stop offset="1" stop-color="#c8802a"/></radialGradient>'
    defs += litgrad()
    o = sky()
    if dark:
        o += stars(60, 3, "#ffe9c9", 190)
    else:
        o += cloud(520, 60, .9, "#fff8ee", .9, 24, 80) + cloud(300, 90, .7, "#fff8ee", .8, -20, 90)
    # ink-wash mountains in layers with mist between them
    o += ridge(208, 22, 7, 11, "#d4c2b2" if not dark else "#2a1626", op=.7)
    o += haze(214, 250, "#f6e9d6" if not dark else "#24101e", .7)
    o += ridge(240, 16, 9, 12, "#bba899" if not dark else "#22111d", op=.85)
    o += haze(246, 276, "#f3d6b8" if not dark else "#2a1220", .6)
    o += ridge(266, 10, 12, 13, "#a39083" if not dark else "#1c0e18")
    o += far_houses(dark)
    o += cobbles(330, 480, -360, 720, "#a69686" if not dark else "#2c2124", "#8a7a6c" if not dark else "#1c1517", 21)
    o += pagoda(612, 330, dark)
    # red paper scraps from the firecrackers on the ground
    r = random.Random(9)
    o += "".join(f'<rect x="{F(r.uniform(-40, 720))}" y="{F(r.uniform(350, 478))}" width="{F(r.uniform(2, 4))}" height="1.6" fill="#d42a2a" transform="rotate({r.randint(0, 180)} 0 0)" opacity=".0"/>' for _ in range(0))
    o += "".join(f'<path d="M{F(r.uniform(-40, 720))} {F(r.uniform(350, 478))}l{F(r.uniform(2, 4))} {F(r.uniform(-1, 1))}" stroke="#d42a2a" stroke-width="1.6"/>' for _ in range(70))
    o += dragon(dark)
    # spectators in the foreground, seen from behind
    tops = ["#2a3a5a", "#7a2a2a", "#3a5a3a", "#5a4a3a", "#c8202c", "#2a2a2a"]
    for k in range(9):
        x = -30 + k * 36 + (k % 2) * 8
        o += back_person(x, 482, 34 + (k % 3) * 3, tops[k % 6], HAIRS[k % 3], SKINS[k % 4], hat="#c8202c" if k == 4 else None)
    # lanterns
    for (x0, y0, x1, y1, sag, n, s) in [(300, 14, 740, 6, 30, 7, 1.15), (440, 118, 740, 92, 22, 4, .9)]:
        o += cord(x0, y0, x1, y1, sag, "#3a2a20", .9)
        for i, (x, y, _t) in enumerate(curve_pts(x0, y0, x1, y1, sag, n)):
            o += lantern(x, y + 31 * s, s, dark, i)
    o += plum(dark)
    petal = '<ellipse rx="2.2" ry="1.4" fill="#f4a7bd"/>'
    o += "".join(falling(petal, r.uniform(-40, 700), r.uniform(-90, -30), r.uniform(12, 18), r.uniform(0, 16)) for _ in range(18))
    return svg(o, defs)


# --------------------------------------------------------------------------------------------- s_diwali
DIYA = ('<defs><symbol id="diya" overflow="visible"><path d="M-7.4 0q7.4 7.6 14.8 0q-2-1.8-7.4-1.8t-7.4 1.8z" fill="#b5532a"/>'
        '<path d="M-5.6-.6q5.6-1.4 11.2 0" stroke="#5a2410" stroke-width="1.1" fill="none"/><path d="M-7.4 0q7.4 7.6 14.8 0" stroke="#e8a24a" stroke-width=".8" fill="none"/>'
        '<path d="M-5 2.2h10" stroke="#f2c25a" stroke-width=".7" stroke-dasharray=".8 1"/><path d="M5-.8l3-1.2" stroke="#b5532a" stroke-width="1.6" stroke-linecap="round"/></symbol></defs>')


def diya(x, y, s, lit=True, i=0):
    """A clay oil lamp (needs DIYA, and FLAMES when lit)."""
    o = f'<use href="#diya" transform="translate({F(x)} {F(y)}) scale({F(s)})"/>'
    if lit:
        o += flame(x + 6.6 * s, y - 2 * s, s * .95, i)
    return o


def rangoli(cx, cy, r):
    rings = [("#e2362f", 1.0, 16, "#ff6a5a"), ("#f39a1d", .8, 16, "#ffc04a"), ("#f7d33a", .62, 12, "#fff08a"),
             ("#e64a9a", .48, 12, "#ff8ac4"), ("#2a9d6a", .36, 8, "#5ad09a"), ("#3a5ac8", .24, 8, "#7a9aff")]
    o = f'<g transform="translate({cx} {cy}) scale(1 .32)">'
    for j in range(24):
        a = j * 2 * math.pi / 24
        o += f'<path d="M{F(r * 1.06 * math.cos(a))} {F(r * 1.06 * math.sin(a))}l{F(r * .16 * math.cos(a - .26))} {F(r * .16 * math.sin(a - .26))}l{F(r * .16 * math.cos(a + 1.3))} {F(r * .16 * math.sin(a + 1.3))}z" fill="#3a5ac8"/>'
    for c, k, n, hi in rings:
        rr = r * k
        for j in range(n):
            a = j * 360 / n + (180 / n if k in (.8, .48) else 0)
            o += (f'<g transform="rotate({F(a)})"><path d="M0 0c{F(rr * .24)}-{F(rr * .36)} {F(rr * .2)}-{F(rr * .8)} 0-{F(rr)}c-{F(rr * .2)} {F(rr * .2)}-{F(rr * .24)} {F(rr * .64)} 0 {F(rr)}z" fill="{c}"/>'
                  f'<path d="M0 -{F(rr * .25)}v-{F(rr * .6)}" stroke="{hi}" stroke-width="{F(rr * .04)}"/></g>')
    o += '<circle r="13" fill="#fff8e0"/><circle r="7" fill="#e2362f"/><circle r="3" fill="#f7d33a"/>'
    for j in range(36):
        a = j * 2 * math.pi / 36
        o += f'<circle cx="{F(r * 1.2 * math.cos(a))}" cy="{F(r * 1.2 * math.sin(a))}" r="3.4" fill="#fff"/>'
    o += "</g>"
    for j in range(10):
        a = j * 2 * math.pi / 10 + .3
        o += diya(cx + r * 1.36 * math.cos(a), cy + r * 1.36 * math.sin(a) * .32 + 1, .85, True, j)
    return o


def jali(x, y, w, h, col):
    """Pierced stone screen: a lattice of small diamonds."""
    d = ""
    step = 7
    for k in range(int(-h / step), int(w / step) + 1):
        d += f"M{F(x + k * step)} {F(y)}l{F(h)} {F(h)}"
        d += f"M{F(x + k * step)} {F(y + h)}l{F(h)} {F(-h)}"
    cid = f"j{int(x)}{int(y)}"
    return f'<clipPath id="{cid}"><rect x="{F(x)}" y="{F(y)}" width="{F(w)}" height="{F(h)}"/></clipPath><path d="{d}" stroke="{col}" stroke-width="1.3" clip-path="url(#{cid})"/>'


def cusp_arch(ax, top, ww, hh):
    return (f"M{F(ax)} {F(top + hh)}V{F(top + 22)}q0-8 {F(ww * .16)}-10q{F(ww * .1)}-12 {F(ww * .34)}-12"
            f"q{F(ww * .24)} 0 {F(ww * .34)} 12q{F(ww * .16)} 2 {F(ww * .16)} 10V{F(top + hh)}z")


def chhatri(cx, base, w, wall, shade, trim, win, dark):
    o = f'<rect x="{F(cx - w / 2)}" y="{F(base - 34)}" width="{w}" height="34" fill="{wall}"/>'
    o += f'<rect x="{F(cx - w / 2)}" y="{F(base - 34)}" width="{F(w * .15)}" height="34" fill="{shade}"/>'
    for k in range(3):
        px = cx - w / 2 + 3 + k * (w - 6) / 3
        o += f'<path d="{cusp_arch(px + 1.5, base - 30, (w - 6) / 3 - 3, 28)}" fill="{win}"/>'
    o += f'<path d="M{F(cx - w / 2 - 6)} {F(base - 34)}h{F(w + 12)}l-4-4h{F(-w - 4)}z" fill="{trim}"/>'
    o += f'<path d="M{F(cx - w / 2 - 2)} {F(base - 38)}q0-{F(w * .7)} {F(w / 2 + 2)}-{F(w * .78)}q{F(w / 2 + 2)} {F(w * .08)} {F(w / 2 + 2)} {F(w * .78)}z" fill="{shade}"/>'
    o += "".join(f'<path d="M{F(cx + k * w * .14)} {F(base - 38)}q{F(-k * w * .04)}-{F(w * .5)} {F(-k * w * .14)}-{F(w * .76)}" stroke="{wall}" stroke-width=".8" fill="none" opacity=".5"/>' for k in (-3, -2, -1, 1, 2, 3))
    o += f'<path d="M{F(cx - w / 2 - 2)} {F(base - 38)}q0-{F(w * .7)} {F(w / 2 + 2)}-{F(w * .78)}q{F(-w * .3)} {F(w * .2)} {F(-w * .3)} {F(w * .78)}z" fill="#fff" opacity=".12"/>'
    o += (f'<path d="M{F(cx)} {F(base - 38 - w * .78)}v-8" stroke="#d9a233" stroke-width="1.6"/>'
          f'<circle cx="{F(cx)}" cy="{F(base - 48 - w * .78)}" r="2.6" fill="#d9a233"/><ellipse cx="{F(cx)}" cy="{F(base - 40 - w * .78)}" rx="3.4" ry="1.4" fill="#d9a233"/>')
    return o


def marigold_garland(x0, y0, x1, sag, n):
    o = ""
    for i, (px, py, _t) in enumerate(curve_pts(x0, y0, x1, y0, sag, n)):
        c = "#f39a1d" if i % 3 else "#f7c531"
        o += f'<circle cx="{F(px)}" cy="{F(py)}" r="2.9" fill="{c}"/><circle cx="{F(px - .8)}" cy="{F(py - .8)}" r="1.1" fill="#ffe28a" opacity=".7"/>'
    return o


def haveli(x0, base, dark):
    wall, wall2, shade, trim = ("#e6c194", "#d9b080", "#b98d5c", "#9a4a24") if not dark else ("#6a4836", "#5c3e2e", "#46301f", "#7e4020")
    win = "#5a3424" if not dark else "#ffc861"
    curtain = "#c8302a" if not dark else "#d8582a"
    w = 260
    o = f'<rect x="{x0}" y="{base - 196}" width="{w}" height="196" fill="{wall}"/>'
    # stone courses and a darker plinth
    o += "".join(f'<path d="M{x0} {base - 196 + k * 7}h{w}" stroke="{shade}" stroke-width=".5" opacity=".45"/>' for k in range(28))
    r = random.Random(3)
    o += f'<path d="{"".join(f"M{round(x0 + r.uniform(0, w))} {base - 196 + k * 7}v7" for k in range(28) for _ in range(6))}" stroke="{shade}" stroke-width=".5" opacity=".4"/>'
    o += f'<rect x="{x0}" y="{base - 196}" width="10" height="196" fill="{shade}" opacity=".6"/>'
    o += f'<rect x="{x0}" y="{base - 14}" width="{w}" height="14" fill="{wall2}"/><path d="M{x0} {base - 14}h{w}" stroke="{trim}" stroke-width="1.6"/>'
    # crenellated parapet with a running frieze
    o += f'<rect x="{x0 - 4}" y="{base - 202}" width="{w + 8}" height="8" fill="{trim}"/>'
    o += "".join(f'<path d="M{x0 + 2 + k * 8} {base - 200}l3 2-3 2-3-2z" fill="{wall}"/>' for k in range(33))
    for k in range(14):
        o += f'<path d="M{x0 - 2 + k * 19} {base - 202}v-9q5-6 10 0v9z" fill="{wall}"/><path d="M{x0 - 2 + k * 19} {base - 211}q5-6 10 0" stroke="{shade}" stroke-width=".8" fill="none"/>'
    o += chhatri(x0 + 46, base - 202, 38, wall, shade, trim, win, dark) + chhatri(x0 + w - 46, base - 202, 38, wall, shade, trim, win, dark)
    # upper floor: four cusped arches in a projecting jharokha balcony on brackets
    top, hh = base - 178, 62
    o += f'<rect x="{x0 + 12}" y="{top - 6}" width="{w - 24}" height="6" fill="{trim}"/>'
    o += "".join(f'<path d="M{x0 + 14 + k * 9.4} {top - 6}l4.7-5 4.7 5z" fill="{trim}"/>' for k in range(25))
    aw = (w - 30) / 4
    for k in range(4):
        ax = x0 + 15 + k * aw + 7
        ww = aw - 14
        d = cusp_arch(ax, top, ww, hh)
        o += f'<path d="{d}" fill="{win}"/>'
        if not dark:
            o += jali(ax, top + 6, ww, hh - 6, wall2)
        else:
            o += f'<path d="{d}" fill="url(#litgrad)" opacity=".55"/>'
            o += f'<path d="M{F(ax)} {F(top + 24)}q{F(ww * .3)} {F(hh * .4)} {F(ww * .16)} {F(hh - 24)}H{F(ax)}zM{F(ax + ww)} {F(top + 24)}q{F(-ww * .3)} {F(hh * .4)} {F(-ww * .16)} {F(hh - 24)}H{F(ax + ww)}z" fill="{curtain}" opacity=".85"/>'
            # a lamp hanging inside each arch
            o += f'<path d="M{F(ax + ww / 2)} {top + 10}v18" stroke="#7a4a20" stroke-width=".6"/><path d="M{F(ax + ww / 2 - 4)} {top + 28}h8l-2 6h-4z" fill="#d9a233"/>'
        o += f'<path d="{d}" fill="none" stroke="{trim}" stroke-width="2.6"/><path d="{d}" fill="none" stroke="{wall}" stroke-width=".8" transform="translate(0 -3)" opacity=".6"/>'
        o += f'<rect x="{F(ax - 5)}" y="{top + 8}" width="4" height="{hh - 8}" fill="{wall2}"/><rect x="{F(ax - 6)}" y="{top + 4}" width="6" height="4" fill="{trim}"/>'
    o += f'<rect x="{x0 + 10}" y="{top + hh}" width="{w - 20}" height="6" fill="{trim}"/>'
    o += "".join(f'<path d="M{x0 + 14 + k * 12} {top + hh + 6}v9" stroke="{trim}" stroke-width="2.2"/>' for k in range(20))
    o += f'<rect x="{x0 + 10}" y="{top + hh + 14}" width="{w - 20}" height="4" fill="{trim}"/>'
    for k in range(6):
        bx = x0 + 22 + k * 44
        o += f'<path d="M{bx} {top + hh + 18}q4 10 0 16q-4-6-6-16z" fill="{shade}"/>'
    # cornice + toran of marigolds and mango leaves over the ground floor
    gtop = base - 100
    o += f'<rect x="{x0}" y="{gtop - 8}" width="{w}" height="8" fill="{trim}"/>'
    for k in range(10):
        cx = x0 + 13 + k * 26
        o += marigold_garland(cx - 13, gtop, cx + 13, 6, 7)
        o += f'<path d="M{cx} {gtop + 6}v13" stroke="#f39a1d" stroke-width="3" stroke-dasharray="2.6 .8"/>'
        o += f'<path d="M{cx - 3.4} {gtop + 19}q3.4 7 6.8 0q-3.4-2-6.8 0z" fill="#3c8a4a"/><path d="M{cx} {gtop + 19}v5" stroke="#2a6a3a" stroke-width=".5"/>'
    # ground floor: a carved door between two arched windows
    for ax, ww in [(x0 + 22, 52), (x0 + w - 74, 52)]:
        d = cusp_arch(ax, gtop + 20, ww, 66)
        o += f'<path d="{d}" fill="{win}"/>'
        o += jali(ax, gtop + 32, ww, 54, wall2) if not dark else f'<path d="{d}" fill="url(#litgrad)" opacity=".55"/>'
        o += f'<path d="{d}" fill="none" stroke="{trim}" stroke-width="2.6"/>'
    dx, dw = x0 + w / 2 - 34, 68
    o += f'<path d="M{F(dx - 8)} {base - 14}V{gtop + 34}q{F(dw / 2 + 8)}-34 {F(dw + 16)} 0V{base - 14}z" fill="{wall2}"/>'
    o += f'<path d="M{F(dx)} {base - 14}V{gtop + 40}q{F(dw / 2)}-28 {F(dw)} 0V{base - 14}z" fill="{"#6a2e16" if not dark else "#4a1e0e"}"/>'
    o += f'<path d="M{F(dx + dw / 2)} {gtop + 26}V{base - 14}" stroke="#3a1608" stroke-width="1.4"/>'
    for m in range(2):
        for n in range(4):
            px = dx + 6 + m * (dw / 2)
            o += f'<rect x="{F(px)}" y="{gtop + 44 + n * 13}" width="{F(dw / 2 - 12)}" height="9" fill="none" stroke="#c8902a" stroke-width=".8"/>'
    o += "".join(f'<circle cx="{F(dx + 4 + m * 7.6)}" cy="{gtop + 40 + (abs(m - 4) ** 2) * .9:.1f}" r="1" fill="#d9a233"/>' for m in range(9))
    o += f'<circle cx="{F(dx + dw / 2 - 4)}" cy="{base - 46}" r="2" fill="#d9a233"/><circle cx="{F(dx + dw / 2 + 4)}" cy="{base - 46}" r="2" fill="#d9a233"/>'
    # brass urns with marigold heaps either side of the door
    for ux in (dx - 20, dx + dw + 20):
        o += (f'<path d="M{F(ux - 8)} {base - 14}q-2-12 3-16h10q5 4 3 16z" fill="#c89a3a"/><path d="M{F(ux - 6)} {base - 26}q2 6 0 12" stroke="#fff" stroke-width="1.2" fill="none" opacity=".35"/>'
              + "".join(f'<circle cx="{F(ux - 6 + j % 4 * 4)}" cy="{base - 31 - j // 4 * 3}" r="2.8" fill="{"#f39a1d" if j % 2 else "#f7c531"}"/>' for j in range(10)))
    # steps, each carrying a row of diyas
    for k in range(3):
        sx, sw = x0 - 12 - k * 12, w + 24 + k * 24
        o += f'<rect x="{sx}" y="{base + k * 8}" width="{sw}" height="8" fill="{wall2 if k % 2 else shade}"/><path d="M{sx} {base + k * 8}h{sw}" stroke="#fff" stroke-width=".7" opacity=".3"/>'
        n = 13 + k * 2
        for j in range(n):
            o += diya(sx + 8 + j * (sw - 16) / (n - 1), base + k * 8, .72, True, j + k)
    for j in range(12):
        o += diya(x0 + 8 + j * 22.4, base - 211, .66, True, j)
    return o


def kandil(x, y, s, i, dark):
    body, body2 = ("#e8482a", "#c43018") if not dark else ("#ff6a3a", "#e04a20")
    hang = 70 * s
    g = (f'<path d="M{F(x)} {F(y - 24 * s - hang)}v{F(hang)}" stroke="#3a2a20" stroke-width=".8"/>'
         f'<path d="M{F(x)} {F(y - 24 * s)}l{F(15 * s)} {F(15 * s)}l{F(-15 * s)} {F(15 * s)}l{F(-15 * s)} {F(-15 * s)}z" fill="{body}"/>'
         f'<path d="M{F(x)} {F(y - 24 * s)}l{F(15 * s)} {F(15 * s)}l{F(-15 * s)} {F(15 * s)}z" fill="{body2}"/>'
         f'<path d="M{F(x)} {F(y - 24 * s)}v{F(30 * s)}M{F(x - 15 * s)} {F(y - 9 * s)}h{F(30 * s)}" stroke="#f7d33a" stroke-width="{F(1.2 * s)}"/>'
         f'<path d="M{F(x - 7.5 * s)} {F(y - 16.5 * s)}l{F(15 * s)} {F(15 * s)}M{F(x + 7.5 * s)} {F(y - 16.5 * s)}l{F(-15 * s)} {F(15 * s)}" stroke="#f7d33a" stroke-width="{F(.6 * s)}" opacity=".7"/>'
         + "".join(f'<path d="M{F(x + dx * s)} {F(y + 6 * s - abs(dx) * s)}q{F(dx * .2 * s)} {F(14 * s)} {F(dx * .4 * s)} {F(26 * s)}"'
             f' stroke="#f7d33a" stroke-width="{F(1 * s)}" stroke-dasharray="{F(3 * s)} {F(1.4 * s)}" fill="none"/>' for dx in (-12, -6, 0, 6, 12))
         + "".join(f'<path d="M{F(x + dx * s)} {F(y + 6 * s - abs(dx) * s)}q{F(dx * .2 * s)} {F(14 * s)} {F(dx * .4 * s)} {F(26 * s)}" stroke="#e8482a" stroke-width="{F(.8 * s)}" fill="none" opacity=".7"/>' for dx in (-9, -3, 3, 9)))
    return motion(f"<g>{sway(x, y - 24 * s - hang, 3, 5 + i * .5, i)}{g}</g>")


def firework(cx, cy, r, color, dur, delay, n=34):
    rays = "".join(f'<path d="M{F(r * .2 * math.cos(a))} {F(r * .2 * math.sin(a))}Q{F(r * .7 * math.cos(a))} {F(r * .7 * math.sin(a))} {F(r * math.cos(a))} {F(r * math.sin(a) + r * .18)}"/>'
                   for a in [k * 2 * math.pi / n for k in range(n)])
    tips = "".join(f'<circle cx="{F(r * math.cos(a))}" cy="{F(r * math.sin(a) + r * .18)}" r="1.4"/>' for a in [k * 2 * math.pi / n for k in range(n)])
    return motion(f'<g transform="translate({cx} {cy})"><g stroke="{color}" stroke-width="1" stroke-dasharray="2.2 1.6" fill="{color}" stroke-linecap="round">'
            f'<animateTransform attributeName="transform" type="scale" values=".15;1;1.06" keyTimes="0;.3;1" dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;.3;1" dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/>{rays}{tips}</g></g>')


def sky_lantern(x, y, s, dur, delay):
    body = (f'<path d="M{F(-7 * s)} 0h{F(14 * s)}l{F(2 * s)} {F(-16 * s)}h{F(-18 * s)}z" fill="#ffb24a"/>'
            f'<path d="M{F(-7 * s)} 0h{F(14 * s)}l{F(2 * s)} {F(-16 * s)}h{F(-18 * s)}z" fill="url(#lanpaper)"/>'
            f'<path d="M{F(-3 * s)} 0l{F(-1 * s)} {F(-16 * s)}M{F(3 * s)} 0l{F(1 * s)} {F(-16 * s)}" stroke="#e07a2a" stroke-width=".5" opacity=".6"/>'
            f'<path d="M{F(-7 * s)} 0h{F(14 * s)}" stroke="#8a4a20" stroke-width="1"/>')
    return motion(f'<g transform="translate({x} {y - 60})"><animateTransform attributeName="transform" type="translate" values="{x} {y};{x + 30} {y - 120}" dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.8;1" dur="{dur}s" begin="-{delay}s" repeatCount="indefinite"/>{body}</g>')


def sparkler(x, y, s):
    o = f'<path d="M{F(x)} {F(y)}l{F(6 * s)} {F(-14 * s)}" stroke="#7a7a7a" stroke-width="{F(.8 * s)}"/>'
    tx, ty = x + 6 * s, y - 14 * s
    for k in range(14):
        a = k * 2 * math.pi / 14
        ln = (5 + (k * 7) % 5) * s
        o += motion(f'<path d="M{F(tx)} {F(ty)}l{F(ln * math.cos(a))} {F(ln * math.sin(a))}" stroke="#fff3b0" stroke-width="{F(.7 * s)}">'
              f'<animate attributeName="opacity" values="1;.1;1" dur="{.3 + k % 3 * .1:.1f}s" repeatCount="indefinite"/></path>')
    return o


def diwali(dark):
    defs = lin("sky", [(0, "#fbe6c8"), (.5, "#f8c696"), (1, "#f2a676")] if not dark else [(0, "#0b0824"), (.55, "#211444"), (1, "#4a2046")])
    defs += lin("lanpaper", [(0, "#ffe6a0"), (1, "#ff8a2a")]) + litgrad()
    o = sky() + FLAMES + DIYA
    if dark:
        o += stars(50, 9, "#fff2d6", 170)
        for cx, cy, r, c, d, dl in [(610, 56, 46, "#f7c531", 3.4, 1.0), (690, 112, 34, "#ff6a8a", 3.8, 1.2), (540, 104, 28, "#7ee0b0", 3.1, .9), (470, 40, 24, "#b08aff", 3.6, 2.2)]:
            o += firework(cx, cy, r, c, d, dl)
        for x, y, d, dl in [(470, 230, 26, 4), (520, 260, 30, 12), (660, 240, 28, 20), (700, 280, 32, 6)]:
            o += sky_lantern(x, y, 1, d, dl)
    else:
        o += cloud(540, 64, 1.1, "#fff6ea", .95, 24, 80) + cloud(260, 60, .8, "#fff6ea", .9, -20, 90) + cloud(690, 120, .6, "#fff6ea", .9, 16, 70)
        for k in range(5):  # kites
            kx, ky = 470 + k * 50, 70 + (k * 37) % 70
            c = ["#e2362f", "#3a5ac8", "#2a9d6a", "#f39a1d", "#e64a9a"][k]
            o += motion(f'<g>{sway(kx, ky, 8, 3 + k * .4)}<path d="M{kx} {ky - 9}l7 9-7 9-7-9z" fill="{c}"/>'
                f'<path d="M{kx} {ky - 9}v18M{kx - 7} {ky}h14" stroke="#fff" stroke-width=".5" opacity=".7"/><path d="M{kx} {ky + 9}q-6 30 10 60" stroke="#6a5a4a" stroke-width=".4" fill="none"/></g>')
    # distant temple spire and city
    far = "#d9ab84" if not dark else "#2a1838"
    o += ridge(282, 6, 10, 21, blend_(far, .1, dark))
    o += f'<path d="M150 290v-40q6-34 16-50q10 16 16 50v40z" fill="{far}"/><path d="M166 200v-10" stroke="{far}" stroke-width="2"/>'
    o += "".join(f'<path d="M{150 + k * 4} 290v-{40 - k}" stroke="#000" stroke-width=".5" opacity=".15"/>' for k in range(8))
    for k in range(10):
        x = -50 + k * 52
        hgt = 38 + (k * 37 % 30)
        c = "#d2a47e" if not dark else "#2c1a34"
        o += f'<rect x="{x}" y="{300 - hgt}" width="48" height="{hgt + 40}" fill="{c}"/><rect x="{x - 2}" y="{298 - hgt}" width="52" height="4" fill="{blend_(c, -.12, dark)}"/>'
        o += f'<rect x="{x + 30}" y="{290 - hgt}" width="10" height="8" fill="{blend_(c, -.1, dark)}"/>'
        for f in range(int(hgt // 16)):
            for col in range(3):
                lit = dark and (k + f + col) % 3 != 0
                o += f'<rect x="{x + 6 + col * 14}" y="{306 - hgt + f * 16}" width="7" height="9" fill="{"#ffc861" if lit else blend_(c, -.18, dark)}"/>'
        o += fairy(x, 302 - hgt, x + 48, 302 - hgt, 3, 7, "#1a1020" if dark else "#7a5a3a", ["#ffcb5a", "#ff8a3a", "#ff5a6a"], dark, .8)
    o += haze(270, 330, "#f2a676" if not dark else "#4a2046", .35)
    ground = "#c49c78" if not dark else "#2e2030"
    o += f'<rect x="-360" y="330" width="1080" height="150" fill="{big(ground)}"/>'
    r = random.Random(2)
    o += "".join(f'<path d="M{F(r.uniform(-360, 720))} {F(r.uniform(334, 478))}h{F(r.uniform(4, 12))}" stroke="#000" stroke-width=".5" opacity=".08"/>' for _ in range(120))
    o += haveli(450, 330, dark)
    o += rangoli(320, 412, 74)
    # a mother lighting the rangoli diyas, a girl with a sparkler, a boy holding a plate of sweets
    o += person(214, 452, 52, "#d42a6a", "#d42a6a", SKINS[2], HAIRS[0], dress=True, hair_style="bun", arm="wave", accent="#f7c531")
    o += '<path d="M208 414q8-2 12 4l6 34h-6l-6-30z" fill="#f7c531"/>'
    o += person(420, 458, 40, "#f39a1d", "#2a2a5a", SKINS[3], HAIRS[0], arm="up", hair_style="long", hold=lambda hx, hy, s: sparkler(hx, hy + 4 * s, s * 1.4))
    o += person(470, 460, 42, "#2a6ac8", "#efe6d6", SKINS[1], HAIRS[1], arm="wave", accent="#f7c531",
                hold=lambda hx, hy, s: f'<ellipse cx="{F(hx)}" cy="{F(hy)}" rx="{F(7 * s)}" ry="{F(1.8 * s)}" fill="#c89a3a"/>' + "".join(f'<circle cx="{F(hx - 4 * s + k * 2.6 * s)}"'
                    f' cy="{F(hy - 1.8 * s)}" r="{F(1.3 * s)}" fill="{["#f7c531", "#f2e6d0", "#e88a2a", "#f7c531"][k]}"/>' for k in range(4)))
    for k, (x, y) in enumerate([(-20, 440), (50, 456), (130, 440), (560, 446), (628, 460), (700, 442), (590, 470)]):
        o += diya(x, y, 1.15, True, k)
    for i, (x, y) in enumerate([(476, 74), (536, 96), (706, 64)]):
        o += kandil(x, y, .95, i, dark)
    return svg(o, defs)


def blend_(c, t, dark):
    return blend(c, "#ffffff" if t > 0 else "#000000", abs(t))


# --------------------------------------------------------------------------------------------- s_ramadan
def fanous(x, y, s, i, dark, hue=0):
    metal, metal2 = ("#b48a3a", "#8a6420") if not dark else ("#a07a30", "#6a4a18")
    glass = ["url(#gl0)", "url(#gl1)", "url(#gl2)"][hue % 3]
    g = (f'<path d="M{F(x)} {F(y - 30 * s)}v{F(-26 * s)}" stroke="{metal2}" stroke-width="1"/>'
         f'<circle cx="{F(x)}" cy="{F(y - 33 * s)}" r="{F(2.6 * s)}" fill="none" stroke="{metal}" stroke-width="{F(1.2 * s)}"/>'
         f'<path d="M{F(x)} {F(y - 30 * s)}l{F(10 * s)} {F(10 * s)}h{F(-20 * s)}z" fill="{metal}"/>'
         f'<path d="M{F(x)} {F(y - 30 * s)}l{F(10 * s)} {F(10 * s)}h{F(-10 * s)}z" fill="{metal2}"/>'
         + "".join(f'<circle cx="{F(x - 6 * s + k * 4 * s)}" cy="{F(y - 21.6 * s)}" r="{F(.9 * s)}" fill="{metal2}"/>' for k in range(4))
         + f'<path d="M{F(x - 11 * s)} {F(y - 20 * s)}h{F(22 * s)}l{F(3 * s)} {F(6 * s)}v{F(19 * s)}l{F(-6 * s)} {F(9 * s)}h{F(-16 * s)}l{F(-6 * s)} {F(-9 * s)}v{F(-19 * s)}z" fill="{glass}"/>'
         f'<path d="M{F(x - 14 * s)} {F(y - 14 * s)}h{F(28 * s)}M{F(x - 14 * s)} {F(y + 5 * s)}h{F(28 * s)}M{F(x - 4.5 * s)} {F(y - 20 * s)}v{F(34 * s)}M{F(x + 4.5 * s)} {F(y - 20 * s)}v{F(34 * s)}" stroke="{metal}" stroke-width="{F(1.1 * s)}"/>'
         # pierced star motifs in the brass panels
         + "".join(f'<path d="M{F(px)} {F(y - 5 * s)}m0 {F(-4 * s)}l{F(1.2 * s)} {F(2.8 * s)} {F(2.8 * s)} {F(1.2 * s)} {F(-2.8 * s)} {F(1.2 * s)} {F(-1.2 * s)} {F(2.8 * s)} {F(-1.2 * s)}'
                   f' {F(-2.8 * s)} {F(-2.8 * s)} {F(-1.2 * s)} {F(2.8 * s)} {F(-1.2 * s)}z"'
             f' fill="{metal}" opacity=".85"/>'
                   for px in (x - 9.5 * s, x, x + 9.5 * s))
         + f'<path d="M{F(x - 11 * s)} {F(y - 18 * s)}l{F(-2 * s)} {F(4 * s)}v{F(18 * s)}" stroke="#fff" stroke-width="{F(1.3 * s)}" fill="none" opacity=".3"/>'
         f'<path d="M{F(x - 8 * s)} {F(y + 14 * s)}h{F(16 * s)}l{F(-8 * s)} {F(8 * s)}z" fill="{metal}"/>'
         f'<path d="M{F(x)} {F(y + 22 * s)}v{F(6 * s)}" stroke="{metal}" stroke-width="{F(1.4 * s)}"/><circle cx="{F(x)}" cy="{F(y + 29 * s)}" r="{F(1.4 * s)}" fill="{metal}"/>')
    return motion(f"<g>{sway(x, y - 56 * s, 3, 5 + i % 3 * .6, i * .5)}{g}</g>")


def pointed_arch(x, top, w, h):
    return f"M{F(x)} {F(top + h)}V{F(top + w * .5)}Q{F(x)} {F(top + w * .08)} {F(x + w / 2)} {F(top)}Q{F(x + w)} {F(top + w * .08)} {F(x + w)} {F(top + w * .5)}V{F(top + h)}z"


def zellige(x, y, w, h, cols, s=6):
    """A strip of star-and-cross tiles."""
    o = f'<rect x="{F(x)}" y="{F(y)}" width="{F(w)}" height="{F(h)}" fill="{cols[0]}"/>'
    n = int(w // s)
    for k in range(n):
        cx = x + s / 2 + k * s
        o += f'<path d="M{F(cx)} {F(y + h / 2 - s * .4)}l{F(s * .4)} {F(s * .4)}l{F(-s * .4)} {F(s * .4)}l{F(-s * .4)} {F(-s * .4)}z" fill="{cols[1 + k % 2]}"/>'
    return o


def mosque(cx, base, dark):
    wall, wall2, shade = ("#f1e4cc", "#e4d2b2", "#cbb48e") if not dark else ("#3c3456", "#342d4c", "#262040")
    dome, dome2 = ("#3a8a8c", "#2a6a6c") if not dark else ("#24566a", "#1a3e4e")
    win = "#5a4a38" if not dark else "#ffcf73"
    gold = "#d9a233"
    tile = ("#2a6a8a", "#f1e4cc", "#d9a233") if not dark else ("#1a3a52", "#5a5076", "#a07a30")
    o = ""
    # courtyard wall with crenels running across
    o += f'<rect x="{cx - 170}" y="{base - 40}" width="340" height="40" fill="{wall2}"/>'
    o += "".join(f'<path d="M{cx - 170 + k * 12} {base - 40}v-6l6-5 6 5v6z" fill="{wall2}"/>' for k in range(29))
    # minarets: shaft, galleries with muqarnas, lantern, cone, crescent
    for mx in (cx - 116, cx + 116):
        o += f'<rect x="{mx - 9}" y="{base - 214}" width="18" height="214" fill="{wall}"/><rect x="{mx - 9}" y="{base - 214}" width="5" height="214" fill="{shade}" opacity=".7"/>'
        o += "".join(f'<path d="M{mx - 9} {base - 200 + k * 10}h18" stroke="{shade}" stroke-width=".5" opacity=".6"/>' for k in range(20))
        for gy in (base - 150, base - 214):
            o += f'<path d="M{mx - 15} {gy}h30l-3 6h-24z" fill="{wall}"/><path d="M{mx - 15} {gy}h30" stroke="{shade}" stroke-width="1"/>'
            o += "".join(f'<path d="M{mx - 12 + k * 4} {gy + 6}q2 3 4 0" stroke="{shade}" stroke-width=".8" fill="none"/>' for k in range(6))
            o += "".join(f'<rect x="{mx - 15 + k * 4.3}" y="{gy - 6}" width="1.6" height="6" fill="{shade}"/>' for k in range(8))
            o += f'<path d="M{mx - 15} {gy - 6}h30" stroke="{shade}" stroke-width="1.4"/>'
        o += zellige(mx - 9, base - 120, 18, 6, tile, 4.5)
        o += "".join(f'<path d="{pointed_arch(mx - 3, base - 108 + k * 34, 6, 14)}" fill="{win}"/>' for k in range(3))
        o += f'<rect x="{mx - 6}" y="{base - 244}" width="12" height="30" fill="{wall}"/>'
        o += f'<path d="{pointed_arch(mx - 3, base - 240, 6, 18)}" fill="{win}"/>'
        o += f'<path d="M{mx - 8} {base - 244}q8-24 8-38q0 14 8 38z" fill="{dome}"/><path d="M{mx - 8} {base - 244}q8-24 8-38q-2 20-3 38z" fill="#fff" opacity=".12"/>'
        o += f'<path d="M{mx} {base - 282}v-8" stroke="{gold}" stroke-width="1.6"/><circle cx="{mx}" cy="{base - 287}" r="1.6" fill="{gold}"/><path d="M{mx + 3} {base - 298}a5 5 0 1 0 0 8a4 4 0 1 1 0-8z" fill="{gold}"/>'
    # prayer hall: arcade of seven pointed arches with tiled spandrels
    o += f'<rect x="{cx - 100}" y="{base - 98}" width="200" height="98" fill="{wall}"/>'
    o += zellige(cx - 100, base - 98, 200, 8, tile, 6)
    o += f'<rect x="{cx - 100}" y="{base - 102}" width="200" height="4" fill="{shade}"/>'
    o += "".join(f'<path d="M{cx - 100 + k * 8} {base - 102}v-5h4v5z" fill="{wall}"/>' for k in range(25))
    for k in range(7):
        ax = cx - 92 + k * 26.6
        d = pointed_arch(ax, base - 76, 20, 76)
        o += f'<path d="{d}" fill="{win}"/>'
        if dark:
            o += f'<path d="{d}" fill="url(#litgrad)" opacity=".6"/>'
            o += f'<path d="M{F(ax + 10)} {base - 66}v12" stroke="#7a5a20" stroke-width=".5"/><path d="M{F(ax + 7)} {base - 54}h6l-1 5h-4z" fill="{gold}"/>'
        else:
            o += f'<path d="M{F(ax + 2)} {base}V{base - 50}h16V{base}" fill="#000" opacity=".18"/>'
        o += f'<path d="{d}" fill="none" stroke="{shade}" stroke-width="2"/>'
        o += f'<path d="M{F(ax + 10)} {base - 82}l2 2-2 2-2-2z" fill="{tile[2]}"/>'
    # main dome on a drum with windows, ribbed, with a crescent finial
    o += f'<rect x="{cx - 54}" y="{base - 128}" width="108" height="26" fill="{wall}"/>'
    o += zellige(cx - 54, base - 128, 108, 5, tile, 5)
    o += "".join(f'<path d="{pointed_arch(cx - 46 + k * 15, base - 120, 7, 16)}" fill="{win}"/>' for k in range(7))
    dd = f"M{cx - 60} {base - 128}q-4-50 26-70q16-10 34-12q18 2 34 12q30 20 26 70z"
    o += f'<path d="{dd}" fill="{dome}"/>'
    o += "".join(f'<path d="M{F(cx + k * 9)} {base - 128}Q{F(cx + k * 9.6)} {base - 172} {cx} {base - 210}" stroke="{dome2}" stroke-width="1.2" fill="none"/>' for k in range(-6, 7))
    o += f'<path d="M{cx - 60} {base - 128}q-4-50 26-70q16-10 34-12q-34 10-40 82z" fill="#fff" opacity="{.16 if not dark else .07}"/>'
    o += f'<path d="M{cx - 60} {base - 128}h120" stroke="{gold}" stroke-width="2"/>'
    o += f'<path d="M{cx} {base - 210}v-18" stroke="{gold}" stroke-width="2.2"/>' + "".join(f'<circle cx="{cx}" cy="{base - 214 - k * 5}" r="{2.6 - k * .4}" fill="{gold}"/>' for k in range(3))
    o += f'<path d="M{cx + 5} {base - 244}a8 8 0 1 0 0 13a6.4 6.4 0 1 1 0-13z" fill="{gold}"/>'
    for dx in (-78, 78):
        o += f'<path d="M{cx + dx - 22} {base - 102}q0-30 22-36q22 6 22 36z" fill="{dome}"/><path d="M{cx + dx - 22} {base - 102}q0-30 22-36q-12 8-14 36z" fill="#fff" opacity=".12"/>'
        o += f'<path d="M{cx + dx} {base - 138}v-8" stroke="{gold}" stroke-width="1.4"/>'
    # great portal (iwan) with tile frame
    o += f'<rect x="{cx - 22}" y="{base - 100}" width="44" height="100" fill="{tile[0]}"/>'
    o += "".join(f'<path d="M{cx - 22} {base - 100 + k * 6}h4M{cx + 18} {base - 100 + k * 6}h4" stroke="{tile[2]}" stroke-width="1.4"/>' for k in range(17))
    pd = pointed_arch(cx - 16, base - 92, 32, 92)
    o += f'<path d="{pd}" fill="{win}"/>' + (f'<path d="{pd}" fill="url(#litgrad)" opacity=".7"/>' if dark else "")
    o += f'<path d="{pd}" fill="none" stroke="{gold}" stroke-width="1.6"/>'
    o += f'<path d="M{cx - 16} {base - 44}h32" stroke="{gold}" stroke-width=".8"/>' + "".join(f'<path d="M{cx - 14 + k * 4} {base - 60}q2 -6 4 0" stroke="{gold}" stroke-width=".7" fill="none"/>' for k in range(7))
    return o


def palm(x, base, h, dark, seed):
    trunk, trunk2 = ("#8a6a44", "#6a4e30") if not dark else ("#2a2232", "#1e1828")
    leaf, leaf2 = ("#3f7a3a", "#2e5e2a") if not dark else ("#1c2c2e", "#142224")
    r = random.Random(seed)
    o = f'<path d="M{x - 4} {base}q6-{h / 2} -2-{h}h5q8 {h / 2} 1 {h}z" fill="{trunk}"/>'
    o += "".join(f'<path d="M{F(x - 4 + k * .1)} {F(base - h + k * h / 14)}q4 2 8 0" stroke="{trunk2}" stroke-width="1.2" fill="none"/>' for k in range(14))
    tx, ty = x - 1, base - h
    for a in (-170, -140, -110, -80, -50, -20, 10, -195):
        rr = math.radians(a + r.uniform(-6, 6))
        ln = r.uniform(40, 52)
        ex, ey = tx + ln * math.cos(rr), ty + ln * math.sin(rr) + 22
        mx, my = tx + ln * .55 * math.cos(rr), ty + ln * .55 * math.sin(rr) - 6
        o += f'<path d="M{tx} {ty}Q{F(mx)} {F(my)} {F(ex)} {F(ey)}" stroke="{leaf2}" stroke-width="1.4" fill="none"/>'
        for k in range(1, 9):
            t = k / 9
            px = (1 - t) ** 2 * tx + 2 * (1 - t) * t * mx + t * t * ex
            py = (1 - t) ** 2 * ty + 2 * (1 - t) * t * my + t * t * ey
            ll = 12 * math.sin(t * math.pi) + 3
            for side in (-1, 1):
                ang = rr + side * 1.1 + .5
                o += (f'<path d="M{F(px)} {F(py)}q{F(ll * .5 * math.cos(ang))} {F(ll * .5 * math.sin(ang))} {F(ll * math.cos(ang))} {F(ll * math.sin(ang) + 4)}"'
                    f' stroke="{leaf if side > 0 else leaf2}" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
    o += f'<circle cx="{tx - 2}" cy="{ty + 4}" r="3" fill="#7a4a2a"/><circle cx="{tx + 3}" cy="{ty + 5}" r="3" fill="#6a3a1a"/>'
    return o


def iftar_table(x0, y, dark):
    cloth = "#f4ecdc" if not dark else "#d8ccb4"
    o = f'<path d="M{x0} {y}h190l8 18h-206z" fill="{cloth}"/><path d="M{x0 - 8} {y + 18}h206v8h-206z" fill="{blend(cloth, "#000000", .12)}"/>'
    o += "".join(f'<path d="M{x0 - 8 + k * 10} {y + 26}l5 5 5-5" fill="#c84a3a"/>' for k in range(21))
    o += f'<path d="M{x0 + 6} {y + 26}v24M{x0 + 184} {y + 26}v24" stroke="#6a4a30" stroke-width="3"/>'
    # dishes: dates, bread, soup bowls, a tea set, glasses of juice, a small fanous
    o += f'<ellipse cx="{x0 + 30}" cy="{y + 8}" rx="16" ry="4.4" fill="#d8d0c0"/>' + "".join(f'<ellipse cx="{x0 + 20 + k * 4}" cy="{y + 6 - k % 2}" rx="2.6" ry="1.6" fill="#6a2a14"/>' for k in range(6))
    o += f'<ellipse cx="{x0 + 70}" cy="{y + 9}" rx="13" ry="3.6" fill="#e8b878"/><ellipse cx="{x0 + 70}" cy="{y + 7}" rx="11" ry="3" fill="#d89a58"/>'
    for bx in (x0 + 102, x0 + 128):
        o += f'<path d="M{bx - 9} {y + 6}q9 8 18 0z" fill="#2a6a8a"/><ellipse cx="{bx}" cy="{y + 6}" rx="9" ry="2.4" fill="#c86a2a"/>'
    o += f'<path d="M{x0 + 152} {y + 10}q-2-12 6-14h6q8 2 6 14z" fill="#c89a3a"/><path d="M{x0 + 170} {y}q8-2 6 6" stroke="#c89a3a" stroke-width="1.6" fill="none"/><path d="M{x0 + 161} {y - 4}v-3" stroke="#c89a3a" stroke-width="2"/>'
    for gx in (x0 + 50, x0 + 88, x0 + 180):
        o += f'<path d="M{gx - 3} {y + 8}l1-10h4l1 10z" fill="#e8642a" opacity=".85"/><path d="M{gx - 2.4} {y - 1}h4.8" stroke="#fff" stroke-width=".5" opacity=".6"/>'
    o += fanous(x0 + 96, y - 12, .45, 7, dark, 1)
    return o


def ramadan(dark):
    defs = lin("sky", [(0, "#f6e6c4"), (.5, "#f2c890"), (1, "#e8a46a")] if not dark else [(0, "#060a22"), (.55, "#131a46"), (1, "#2c2654")])
    defs += lin("gl0", [(0, "#c76a3a"), (.5, "#f0b46a"), (1, "#c76a3a")] if not dark else [(0, "#d9862a"), (.5, "#ffe29a"), (1, "#d9862a")], 1, 0)
    defs += lin("gl1", [(0, "#2a7a6a"), (.5, "#7ac8a8"), (1, "#2a7a6a")] if not dark else [(0, "#3aa080"), (.5, "#c8ffd8"), (1, "#3aa080")], 1, 0)
    defs += lin("gl2", [(0, "#a83a4a"), (.5, "#f08a8a"), (1, "#a83a4a")] if not dark else [(0, "#d84a5a"), (.5, "#ffc8c0"), (1, "#d84a5a")], 1, 0)
    defs += litgrad()
    o = sky()
    if dark:
        o += stars(100, 13, "#fff", 240)
    else:
        o += cloud(450, 70, .8, "#fff6e6", .85, 20, 90) + cloud(680, 150, .6, "#fff6e6", .8, -14, 80)
    mc = "#fff3cf" if dark else "#fffaf0"
    o += f'<path d="M560 54a36 36 0 1 0 32 56a30 30 0 1 1-32-56z" fill="{mc}" opacity="{1 if dark else .9}"/>'
    o += '<path d="M560 54a36 36 0 1 0 32 56a30 30 0 0 1-26-6a34 34 0 0 1-6-50z" fill="#000" opacity=".05"/>'
    o += f'<path d="M601 66l3 8 8.4.4-6.6 5.2 2.4 8-7.2-4.6-7.2 4.6 2.4-8-6.6-5.2 8.4-.4z" fill="{mc}"/>'
    # dunes with wind ripples
    for y, amp, seed, c in [(292, 18, 31, "#e8b880" if not dark else "#2c2644"), (316, 14, 32, "#dca66c" if not dark else "#25203a")]:
        o += ridge(y, amp, 6, seed, c)
        o += "".join(f'<path d="M{-360 + k * 70 + (y % 7) * 5} {y + 14 + k % 3 * 4}q20-4 40 0" stroke="{blend(c, "#000000", .15)}" stroke-width=".8" fill="none"/>' for k in range(16))
    o += haze(280, 330, "#e8a46a" if not dark else "#2c2654", .4)
    # far town: cubes, small domes, a water tower, lights at night
    r = random.Random(5)
    for k in range(12):
        x = -50 + k * 42
        hh = 24 + k * 13 % 24
        c = "#e9cfa6" if not dark else "#2e2846"
        o += f'<rect x="{x}" y="{332 - hh}" width="38" height="{hh}" fill="{c}"/><rect x="{x}" y="{332 - hh}" width="6" height="{hh}" fill="#000" opacity=".08"/>'
        if k % 3 == 0:
            o += f'<path d="M{x + 7} {332 - hh}q12-18 24 0z" fill="{c}"/>'
        for w_ in range(2):
            lit = dark and r.random() < .7
            o += f'<path d="{pointed_arch(x + 8 + w_ * 14, 338 - hh, 6, 9)}" fill="{"#ffcf73" if lit else blend(c, "#000000", .25)}"/>'
    o += fairy(-50, 304, 450, 300, 10, 30, "#3a3050" if dark else "#7a6a50", ["#ffd27a", "#9af0c8"], dark, .8)
    o += palm(444, 344, 86, dark, 1) + palm(716, 340, 104, dark, 2)
    o += mosque(590, 344, dark)
    # courtyard paving with a star-tile border and a fountain
    pave = "#dcc09a" if not dark else "#1f1b32"
    o += f'<rect x="-360" y="342" width="1080" height="138" fill="{big(pave)}"/>'
    o += zellige(-360, 342, 1080, 10, ("#2a6a8a", "#f1e4cc", "#d9a233") if not dark else ("#1a3a52", "#4a4266", "#806020"), 10)
    for k in range(-15, 30):
        o += f'<path d="M{360 + k * 14} 352L{360 + k * 52} 480" stroke="#000" stroke-width=".5" opacity=".1"/>'
    for k in range(6):
        o += f'<path d="M-360 {360 + k * k * 4}H720" stroke="#000" stroke-width=".5" opacity=".1"/>'
    # fountain
    fx, fy = 600, 404
    o += f'<path d="M{fx - 44} {fy}h88l-6 16h-76z" fill="{"#f1e4cc" if not dark else "#3c3456"}"/><path d="M{fx - 44} {fy}h88" stroke="#2a6a8a" stroke-width="3"/>'
    o += f'<path d="M{fx - 40} {fy + 2}h80" stroke="#7ac8d8" stroke-width="2" opacity=".8"/><path d="M{fx - 5} {fy}v-22h10v22z" fill="{"#e4d2b2" if not dark else "#342d4c"}"/>'
    o += f'<ellipse cx="{fx}" cy="{fy - 22}" rx="14" ry="3" fill="{"#e4d2b2" if not dark else "#342d4c"}"/>'
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * .35
        o += (motion(f'<path d="M{fx} {fy - 26}q{F(18 * math.cos(a) * 1.4)} -10 {F(28 * math.cos(a))} 22" stroke="#bfe8f2" stroke-width="1.2"'
            f' fill="none" stroke-dasharray="3 3"><animate attributeName="stroke-dashoffset" values="0;-6" dur=".5s" repeatCount="indefinite"/></path>'))
    o += iftar_table(250, 428, dark)
    # a family arriving for iftar
    o += person(476, 470, 46, "#2a5a7a", "#2a5a7a", SKINS[2], "#2a5a7a", dress=True, hair_style="long", arm="wave", accent="#d9a233")
    o += person(500, 470, 50, "#f4f0e6", "#f4f0e6", SKINS[3], HAIRS[0], dress=True, hair_style="cap", accent="#f4f0e6")
    o += person(522, 472, 30, "#c84a3a", "#2a2a3a", SKINS[2], HAIRS[1], arm="up",
                hold=lambda hx, hy, s: fanous(hx, hy + 18 * s, s * .5, 9, dark, 2))
    # Eid garland and hanging fanous lanterns
    o += bunting(-48, 332, 300, 338, 16, 13, ["#2a8a6a", "#d9a233", "#3a5aa8", "#c84a3a"], "#6b5a3a", 10, shape="pennant")
    for i, (x, y, s) in enumerate([(468, 92, 1.25), (516, 154, .9), (664, 142, 1.0), (706, 70, .82), (420, 42, .72)]):
        o += fanous(x, y, s, i, dark, i)
    return svg(o, defs)


# --------------------------------------------------------------------------------------------- s_hanukkah
def hanukkiah(cx, base, lit, dark):
    silver, silver2 = ("#cfd4dc", "#9aa2ae") if not dark else ("#c4cad4", "#8a92a0")
    o = f'<path d="M{cx - 24} {base}h48l-8-8h-32z" fill="{silver}"/><path d="M{cx - 24} {base}h48" stroke="{silver2}" stroke-width="1.4"/>'
    o += f'<path d="M{cx - 6} {base - 8}q6-6 12 0z" fill="{silver2}"/><rect x="{cx - 2.6}" y="{base - 66}" width="5.2" height="58" fill="{silver}"/><rect x="{cx - 2.6}" y="{base - 66}" width="1.6" height="58" fill="#fff" opacity=".5"/>'
    for k in range(1, 5):
        rr = k * 17
        o += f'<path d="M{cx - rr} {base - 66}q0 {F(rr * .9)} {rr} {F(rr * .9)}q{rr} 0 {rr}-{F(rr * .9)}" stroke="{silver}" stroke-width="3.2" fill="none"/>'
        o += f'<path d="M{cx - rr - 1} {base - 66}q0 {F(rr * .9)} {rr + 1} {F(rr * .9)}" stroke="#fff" stroke-width=".9" fill="none" opacity=".5"/>'
        o += "".join(f'<circle cx="{F(cx + sx * rr * math.sin(a))}" cy="{F(base - 66 + rr * .9 * (1 - math.cos(a)))}" r="1.4" fill="{silver2}"/>' for sx in (-1, 1) for a in (.6, 1.1))
    cups = [cx - 68, cx - 51, cx - 34, cx - 17, cx + 17, cx + 34, cx + 51, cx + 68]
    o += f'<path d="M{cx - 6} {base - 86}h12l-2 6h-8z" fill="{silver}"/><rect x="{cx - 2}" y="{base - 80}" width="4" height="14" fill="{silver}"/>'
    for x in cups:
        o += f'<path d="M{x - 5} {base - 72}h10l-2 6h-6z" fill="{silver}"/><path d="M{x - 5} {base - 72}h10" stroke="{silver2}" stroke-width=".8"/>'
    cols = ["#3d6fd6", "#f2f4f8", "#e8c45a", "#3d6fd6", "#f2f4f8", "#e8c45a", "#3d6fd6", "#f2f4f8"]
    spots = [(c, base - 72, 20) for c in cups] + [(cx, base - 86, 22)]
    for i, (x, y, hh) in enumerate(spots):
        c = cols[i] if i < 8 else "#f2f4f8"
        o += f'<rect x="{x - 2.2}" y="{y - hh}" width="4.4" height="{hh}" fill="{c}"/><rect x="{x - 2.2}" y="{y - hh}" width="1.3" height="{hh}" fill="#fff" opacity=".45"/>'
        o += f'<path d="M{x - 2.2} {y - hh + 2}q1 2 0 4" stroke="{c}" stroke-width="1.4" fill="none"/><path d="M{x} {y - hh}v-2" stroke="#2a2a2a" stroke-width=".7"/>'
        if lit:
            o += flame(x, y - hh - 1.5, 1.05, i, "#ffb53a", "#fff6c8")
    return o


def dreidel(x, y, s, color, spin, letter):
    body = (f'<path d="M{F(x)} {F(y - 23 * s)}v{F(-9 * s)}" stroke="#6b4a2a" stroke-width="{F(2.6 * s)}" stroke-linecap="round"/>'
            f'<path d="M{F(x - 10 * s)} {F(y - 23 * s)}h{F(20 * s)}v{F(12 * s)}q0 {F(5 * s)}-{F(10 * s)} {F(12 * s)}q-{F(10 * s)}-{F(7 * s)}-{F(10 * s)}-{F(12 * s)}z" fill="{color}"/>'
            f'<path d="M{F(x - 10 * s)} {F(y - 23 * s)}h{F(7 * s)}v{F(12 * s)}q0 {F(6 * s)} {F(3 * s)} {F(12 * s)}q-{F(10 * s)}-{F(7 * s)}-{F(10 * s)}-{F(12 * s)}z" fill="#000" opacity=".2"/>'
            f'<path d="M{F(x - 10 * s)} {F(y - 23 * s)}h{F(20 * s)}" stroke="#fff" stroke-width="{F(.8 * s)}" opacity=".5"/>'
            f'<path d="M{F(x - 6 * s)} {F(y - 23 * s)}l{F(-1 * s)} {F(11 * s)}" stroke="#fff" stroke-width="{F(1.2 * s)}" opacity=".35"/>'
            f'<path d="{letter}" transform="translate({F(x)} {F(y - 17 * s)}) scale({F(s)})" stroke="#f2d27a" stroke-width="1.5" fill="none" stroke-linecap="round"/>')
    return (f'<ellipse cx="{F(x + 3 * s)}" cy="{F(y + 1)}" rx="{F(10 * s)}" ry="{F(2 * s)}" fill="#5a6a8a" opacity=".25"/>'
            + motion(f'<g><animateTransform attributeName="transform" type="rotate" values="-9 {F(x)} {F(y)};9 {F(x)} {F(y)};-9 {F(x)} {F(y)}" dur="{spin}s" repeatCount="indefinite"/>{body}</g>'))


NUN, GIMEL, HEY, SHIN = "M-3 -4h3v8h-3M0 4h3", "M-2 -4h2v5l2 3M0 1l-3 3", "M-3 -4h6v8M-3 -1v5", "M-4 -4v6q4 3 8 0v-6M0 -4v5"


def star_david(x, y, rr, color, w=1.6):
    a = [(x + rr * math.sin(math.radians(k * 120)), y - rr * math.cos(math.radians(k * 120))) for k in range(3)]
    b = [(x + rr * math.sin(math.radians(k * 120 + 60)), y - rr * math.cos(math.radians(k * 120 + 60))) for k in range(3)]

    def p(pts):
        return "M" + "L".join(f"{F(px)} {F(py)}" for px, py in pts) + "Z"
    return f'<path d="{p(a)}{p(b)}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linejoin="round"/>'


def town_house(x, base, w, h, wall, roof, snow, lit, seed, menorah=False):
    r = random.Random(seed)
    o = f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{wall}"/><rect x="{x}" y="{base - h}" width="4" height="{h}" fill="#000" opacity=".12"/>'
    o += f'<path d="M{x - 4} {base - h}l{F(w / 2 + 4)}-{F(w * .42)}l{F(w / 2 + 4)} {F(w * .42)}z" fill="{roof}"/>'
    o += f'<path d="M{x - 5} {base - h + 1}l{F(w / 2 + 5)}-{F(w * .42 + 1)}l{F(w / 2 + 5)} {F(w * .42 + 1)}l-3 2-{F(w / 2 + 2)}-{F(w * .4)}-{F(w / 2 + 2)} {F(w * .4)}z" fill="{snow}"/>'
    o += "".join(f'<path d="M{F(x + 4 + k * (w - 8) / 5)} {base - h + 2}q2 4 0 7" stroke="{snow}" stroke-width="2" fill="none" stroke-linecap="round"/>' for k in range(6))
    o += f'<rect x="{F(x + w * .7)}" y="{F(base - h - w * .38)}" width="6" height="{F(w * .2)}" fill="{roof}"/><rect x="{F(x + w * .7 - 1)}" y="{F(base - h - w * .38 - 2)}" width="8" height="3" fill="{snow}"/>'
    for f in range(2):
        for c in range(2):
            on = lit and r.random() < .7
            wx, wy = x + 6 + c * (w - 22), base - h + 8 + f * 22
            o += (f'<rect x="{F(wx)}" y="{wy}" width="10" height="13" fill="{"#ffc861" if on else blend(wall, "#000000", .35)}"/>'
                  f'<path d="M{F(wx + 5)} {wy}v13M{F(wx)} {wy + 6}h10" stroke="{blend(wall, "#ffffff", .4)}" stroke-width=".8"/><path d="M{F(wx - 1)} {wy + 13}h12" stroke="{snow}" stroke-width="2"/>')
            if menorah and on and f == 1 and c == 0:
                o += "".join(f'<path d="M{F(wx + 1 + k * 1)} {wy + 11}v-3" stroke="#a87a3a" stroke-width=".5"/><circle cx="{F(wx + 1 + k)}" cy="{wy + 7.4}" r=".5" fill="#fff6c8"/>' for k in range(9))
    o += f'<rect x="{F(x + w / 2 - 5)}" y="{base - 16}" width="10" height="16" fill="{blend(wall, "#000000", .45)}"/>'
    return o


def street_lamp(x, base, dark):
    iron = "#2a2f3a"
    o = (f'<path d="M{x} {base}v-64" stroke="{iron}" stroke-width="2.4"/><path d="M{x - 4} {base}h8l-1-6h-6z" fill="{iron}"/>'
         f'<path d="M{x} {base - 64}q0-8 8-8" stroke="{iron}" stroke-width="1.8" fill="none"/>'
         f'<path d="M{x + 4} {base - 72}h8l2 4h-12z" fill="{iron}"/><path d="M{x + 4} {base - 68}h10l-2 10h-6z" fill="{"#ffd98a" if dark else "#dfe6ee"}"/>'
         f'<path d="M{x + 3} {base - 58}h12" stroke="{iron}" stroke-width="1.6"/><path d="M{x + 3} {base - 73}h12" stroke="#fff" stroke-width="2" stroke-linecap="round"/>')
    return o


def hanukkah(dark):
    defs = lin("sky", [(0, "#d8e4f2"), (.6, "#e6edf6"), (1, "#f3e6dc")] if not dark else [(0, "#070f2c"), (.6, "#142450"), (1, "#2a3260")])
    defs += lin("room", [(0, "#f2d8ae"), (1, "#dcb482")] if not dark else [(0, "#8a5a2a"), (.6, "#5a3618"), (1, "#3a2210")])
    defs += litgrad()
    o = sky() + FLAMES
    if dark:
        o += stars(70, 17, "#fff", 200)
        o += '<path d="M150 70a18 18 0 1 0 16 26a14 14 0 1 1-16-26z" fill="#f4f0dc" opacity=".9"/>'
    else:
        o += cloud(240, 80, .9, "#ffffff", .9, 20, 90) + cloud(470, 50, .7, "#ffffff", .85, -14, 80)
    o += ridge(232, 14, 8, 41, "#bccadc" if not dark else "#1a2648", op=.9)
    o += haze(234, 270, "#e6edf6" if not dark else "#142450", .5)
    # snowy pines behind the town
    for k in range(26):
        x = -60 + k * 30 + (k * 13) % 11
        o += conifer(x, 274, 26 + (k * 7) % 14, "#6a8aa2" if not dark else "#16244a", "#f4f7fb" if not dark else "#c8d2e6", random.Random(k))
    walls = ["#a9b8cc", "#c8b8a8", "#9aa8b8", "#b8a898", "#a8b0c0"] if not dark else ["#1c2848", "#2a2440", "#182440", "#262a44", "#1e2a46"]
    roofs = ["#5a6478", "#6a5a50"] if not dark else ["#0e1428", "#140f20"]
    for k in range(10):
        x = -50 + k * 50
        o += town_house(x, 316, 42, 40 + (k * 17) % 24, walls[k % 5], roofs[k % 2], "#f6f9fc" if not dark else "#d4dcec", dark, k, menorah=(k % 3 == 1))
    o += ridge(312, 4, 14, 42, "#f4f7fb" if not dark else "#c9d3e6")
    for x in (-20, 120, 260, 400):
        o += street_lamp(x, 336, dark)
    # the house front with the big window at the right
    wall = "#7d5a4a" if not dark else "#3a2620"
    o += f'<rect x="446" y="40" width="300" height="300" fill="{wall}"/>'
    o += brick_texture(446, 40, 300, 300, "#e6d6c8" if not dark else "#7a5a4a", .35, 12, 5, 4)
    o += '<rect x="446" y="40" width="300" height="300" fill="url(#facade)"/>'
    # stone lintel and sill frame
    o += '<rect x="464" y="98" width="254" height="14" fill="#d6cfc4"/><path d="M464 98h254" stroke="#fff" stroke-width="1" opacity=".6"/><path d="M464 112h254" stroke="#000" stroke-width="1" opacity=".2"/>'
    o += '<rect x="478" y="112" width="226" height="182" fill="url(#room)"/>'
    # interior: wallpaper, framed picture, bookshelf, a plate of sufganiyot, curtains
    o += "".join(f'<path d="M{486 + k * 14} 112v182" stroke="#fff" stroke-width="5" opacity="{.08 if not dark else .04}"/>' for k in range(16))
    o += '<rect x="618" y="132" width="34" height="26" fill="#6a4a2a"/><rect x="621" y="135" width="28" height="20" fill="#8ab0c8"/><path d="M621 155l9-10 6 6 4-4 9 8z" fill="#5a8a5a"/>'
    o += ('<rect x="512" y="128" width="40" height="70" fill="#5a3a22"/>' + "".join(f'<rect x="{515 + (k % 6) * 6}" y="{132 + (k // 6) * 22}" width="5" height="18"'
        f' fill="{["#a83a3a", "#3a5a8a", "#d8b45a", "#3a7a5a", "#7a3a6a", "#c86a2a"][k % 6]}"/>' for k in range(18)) + "".join(f'<path d="M512 {150 + m * 22}h40" stroke="#3a2412" stroke-width="2"/>' for m in range(3)))
    o += '<path d="M478 112h40q-14 90 6 182h-46z" fill="#2f4f8f"/><path d="M704 112h-40q14 90-6 182h46z" fill="#2f4f8f"/>'
    o += "".join(f'<path d="M{486 + k * 8} 112q{-4 + k} 90 {4 + k * 2} 182" stroke="#1f3a6e" stroke-width="1.2" fill="none" opacity=".6"/>' for k in range(4))
    o += "".join(f'<path d="M{696 - k * 8} 112q{4 - k} 90 {-4 - k * 2} 182" stroke="#1f3a6e" stroke-width="1.2" fill="none" opacity=".6"/>' for k in range(4))
    o += '<path d="M478 112h226v10q-113 8-226 0z" fill="#24407a"/>'
    o += hanukkiah(591, 286, True, dark)
    o += '<ellipse cx="664" cy="284" rx="18" ry="3.4" fill="#f4f4f4"/>' + "".join(f'<ellipse cx="{656 + k * 8}" cy="{278 - (k % 2) * 3}" rx="6" ry="4.6" fill="#d8904a"/>'
        f'<ellipse cx="{656 + k * 8}" cy="{275.4 - (k % 2) * 3}" rx="4.4" ry="1.6" fill="#fff"/><circle cx="{657 + k * 8}" cy="{278 - (k % 2) * 3}" r="1.3" fill="#c8202a"/>' for k in range(3))
    # window frame, glass reflection, snowy sill with a little drift
    o += '<rect x="478" y="112" width="226" height="182" fill="none" stroke="#efece6" stroke-width="9"/>'
    o += f'<path d="M488 284L560 122h22L508 284z" fill="#fff" opacity="{.1 if not dark else .04}"/>'
    o += '<rect x="468" y="292" width="246" height="14" fill="#d6cfc4"/><path d="M466 292q60-8 124-2t126 2v-4q-60-6-124-1t-126 1z" fill="#fbfcfe"/>'
    # blue and white lights around the window, garland of stars above
    o += fairy_frame(474, 108, 708, 298, dark)
    o += cord(462, 70, 730, 70, 16, "#c9d3e6", 1)
    for i, (x, y, _t) in enumerate(curve_pts(462, 70, 730, 70, 16, 9)):
        c = "#2f5fc8" if i % 2 else "#f2f5fb"
        o += motion(f'<g>{sway(x, y, 6, 4 + i % 3 * .4, i * .3)}<path d="M{F(x)} {F(y)}v6" stroke="#c9d3e6"/>{star_david(x, y + 14, 7.4, c, 2)}{star_david(x, y + 14, 7.4, "#fff", .6)}</g>')
    # snow in front: footprints, a sled, dreidels and gelt
    snow = "#f6f8fc" if not dark else "#d4dcec"
    o += f'<path d="M-360 338Q100 324 760 344V480H-360z" fill="{big(snow)}"/>'
    o += '<path d="M-360 376Q200 362 760 390" stroke="#c9d3e6" stroke-width="1.4" fill="none"/><path d="M-360 420Q260 404 760 432" stroke="#c9d3e6" stroke-width="1" fill="none"/>'
    o += "".join(f'<ellipse cx="{F(60 + k * 26 + (k % 2) * 4)}" cy="{F(356 + k * 5 + (k % 2) * 6)}" rx="3.4" ry="1.6" fill="#b8c4dc"/>' for k in range(10))
    # a snowman with a blue-and-white scarf, a wooden sled
    o += '<ellipse cx="200" cy="452" rx="26" ry="22" fill="#fbfcfe"/><ellipse cx="200" cy="418" rx="18" ry="16" fill="#fbfcfe"/><ellipse cx="200" cy="392" rx="12" ry="12" fill="#fbfcfe"/>'
    o += '<path d="M182 452q18 22 44 0" stroke="#c9d3e6" stroke-width="4" fill="none"/><path d="M186 420q14 14 30 0" stroke="#c9d3e6" stroke-width="3" fill="none"/>'
    o += '<path d="M188 403h24v5h-24z" fill="#2f5fc8"/><path d="M194 403h4v5h-4zM204 403h4v5h-4z" fill="#fff"/><path d="M206 408l6 16 5-2-4-14z" fill="#2f5fc8"/>'
    o += '<circle cx="196" cy="389" r="1.4" fill="#1a1a1a"/><circle cx="204" cy="389" r="1.4" fill="#1a1a1a"/><path d="M200 393l9 2-9 1z" fill="#ef7a2a"/>'
    o += ''.join(f'<circle cx="200" cy="{414 + k * 8}" r="1.6" fill="#1a1a1a"/>' for k in range(3))
    o += '<path d="M184 412l-20-12M216 412l20-14M164 400l-4-4M236 398l4-5" stroke="#5a3a22" stroke-width="2" stroke-linecap="round"/>'
    o += '<path d="M236 466h52q8 0 10-8" stroke="#8a5a2a" stroke-width="2.4" fill="none"/><path d="M240 458h52" stroke="#a8743a" stroke-width="5"/><path d="M248 458v8M280 458v8" stroke="#8a5a2a" stroke-width="2"/>'
    o += person(370, 462, 62, "#2f5fc8", "#2a2a3a", SKINS[0], HAIRS[3], arm="wave", hair_style="cap", accent="#2f5fc8")
    o += person(410, 464, 50, "#f2f5fb", "#3a3a5a", SKINS[1], HAIRS[1], arm="up", hair_style="long",
                hold=lambda hx, hy, s: f'<rect x="{F(hx - 4 * s)}" y="{F(hy - 4 * s)}" width="{F(8 * s)}" height="{F(6 * s)}" fill="#f2c94c"/><path d="M{F(hx - 4 * s)} {F(hy - 4 * s)}h{F(8 * s)}" stroke="#3d6fd6" stroke-width="{F(1 * s)}"/>')
    o += dreidel(520, 420, 1.3, "#2f5fc8", 1.4, GIMEL) + dreidel(612, 444, 1.1, "#c8cdd6", 1.1, NUN) + dreidel(300, 436, .95, "#e8c45a", 1.6, SHIN) + dreidel(690, 410, .9, "#d84a4a", 1.25, HEY)
    for x, y in [(560, 446), (574, 450), (566, 452), (660, 432), (336, 446), (350, 448)]:
        o += f'<ellipse cx="{x}" cy="{y + 1}" rx="6" ry="2.4" fill="#a8822a"/><ellipse cx="{x}" cy="{y}" rx="6" ry="2.2" fill="#f2c94c"/><ellipse cx="{x - 1.4}" cy="{y - .4}" rx="2" ry=".8" fill="#fff6c8"/>'
    r = random.Random(19)
    flake = '<circle r="1.6" fill="#fff"/>'
    o += "".join(falling(flake, r.uniform(-50, 720), r.uniform(-40, 40), r.uniform(10, 18), r.uniform(0, 16), False) for _ in range(46))
    defs += ('<linearGradient id="facade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".25"/>'
             '<stop offset=".12" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".1"/></linearGradient>')
    return svg(o, defs)


def fairy_frame(x0, y0, x1, y1, dark):
    o = ""
    k = 0
    pts = [(x0 + (x1 - x0) * t / 20, y0) for t in range(21)] + [(x1, y0 + (y1 - y0) * t / 14) for t in range(1, 15)]
    pts += [(x0, y0 + (y1 - y0) * t / 14) for t in range(1, 15)]
    for x, y in pts:
        c = "#5a8aff" if k % 2 else "#ffffff"
        tw = f'<animate attributeName="opacity" values="1;.4;1" dur="{1.6 + k % 3 * .5:.1f}s" begin="-{k * .21 % 2:.1f}s" repeatCount="indefinite"/>' if dark else ""
        o += (motion if dark else str)(f'<circle cx="{F(x)}" cy="{F(y)}" r="1.7" fill="{c}" opacity="{1 if dark else .8}">{tw}</circle>')
        k += 1
    return o


# --------------------------------------------------------------------------------------------- s_kingsday
ORANGE = "#ff7a00"


def gable(x, top, w, kind):
    if kind == "step":
        return (f"M{F(x)} {F(top)}h{F(w * .1)}v-11h{F(w * .12)}v-11h{F(w * .12)}v-11h{F(w * .32)}v11h{F(w * .12)}v11h{F(w * .12)}v11h{F(w * .1)}z")
    if kind == "bell":
        return (f"M{F(x)} {F(top)}q{F(w * .18)} 0 {F(w * .22)}-12q{F(w * .04)}-22 {F(w * .28)}-28q{F(w * .24)} 6 {F(w * .28)} 28q{F(w * .04)} 12 {F(w * .22)} 12z")
    if kind == "neck":
        return (f"M{F(x)} {F(top)}q{F(w * .16)}-2 {F(w * .2)}-10v-24h{F(w * .6)}v24q{F(w * .04)} 8 {F(w * .2)} 10z")
    return f"M{F(x)} {F(top)}l{F(w / 2)}-30l{F(w / 2)} 30z"


def canal_house(x, base, w, h, kind, brick, trim, dark, seed):
    r = random.Random(seed)
    top = base - h
    o = f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{brick}"/>'
    o += f'<path d="{gable(x, top, w, kind)}" fill="{brick}"/>'
    if x >= 290:  # the row behind the cards stays plain: it is barely seen
        o += brick_texture(x, top - 30, w, h + 30, blend(brick, "#ffffff", .3), .25, 10, 4.4, seed)
    o += f'<clipPath id="cg{seed}"><path d="{gable(x, top, w, kind)}"/><rect x="{x}" y="{top}" width="{w}" height="{h}"/></clipPath>'
    o = f'<g clip-path="url(#cg{seed})">{o}</g>'
    o += f'<path d="{gable(x, top, w, kind)}" fill="none" stroke="{trim}" stroke-width="2.2"/>'
    o += f'<rect x="{x}" y="{top}" width="3.4" height="{h}" fill="#000" opacity=".15"/>'
    # hoist beam with hook, a small attic window
    o += f'<path d="M{F(x + w / 2)} {F(top - 20)}v-9M{F(x + w / 2 - 1)} {F(top - 28)}h14" stroke="#4a3a2a" stroke-width="2"/><path d="M{F(x + w / 2 + 12)} {F(top - 28)}v6q0 3 2 2" stroke="#2a2a2a" stroke-width=".8" fill="none"/>'
    o += window(x + w / 2 - 5, top - 18, 10, 12, trim, "#2a3440" if not dark else "#141a24", dark and r.random() < .5, None, (1, 0), False, True, seed)
    floors = int((h - 30) // 36)
    cols = 2 if w < 52 else 3
    for f in range(floors):
        for c in range(cols):
            ww = (w - 10) / cols - 6
            wx = x + 5 + c * (w - 10) / cols + 3
            wy = top + 8 + f * 36
            lit = dark and r.random() < .6
            if x < 290:  # behind the cards: plain panes
                o += f'<rect x="{round(wx)}" y="{wy}" width="{round(ww)}" height="26" fill="{"#ffc861" if lit else ("#2a3440" if not dark else "#141a24")}" stroke="{trim}" stroke-width="1.6"/>'
            else:
                o += window(wx, wy, ww, 26, trim, "#2a3440" if not dark else "#141a24", lit, "#e8e0d0" if (not dark and r.random() < .3) else None, (1, 1), True, False, seed * 10 + f * 3 + c)
            if r.random() < .25:  # window box with orange flowers / a small orange flag
                o += f'<rect x="{F(wx - 1)}" y="{wy + 27}" width="{F(ww + 2)}" height="3" fill="#5a3a2a"/>' + "".join(f'<circle cx="{F(wx + 1 + k * ww / 4)}" cy="{wy + 26}" r="1.6" fill="{ORANGE}"/>' for k in range(5))
        # shutters on narrow houses
    # door with fanlight and stoop with a railing
    dx = x + w / 2 - 8
    o += f'<rect x="{F(dx)}" y="{base - 30}" width="16" height="30" fill="{["#2a4a2a", "#1a2a4a", "#4a1a1a", "#2a2a2a"][seed % 4]}"/>'
    o += f'<path d="M{F(dx)} {base - 30}a8 6 0 0 1 16 0z" fill="{"#ffc861" if dark else "#a8c0d0"}"/><path d="M{F(dx)} {base - 30}h16" stroke="{trim}" stroke-width="1.6"/>'
    o += f'<circle cx="{F(dx + 12)}" cy="{base - 14}" r="1" fill="#d9a233"/><rect x="{F(dx + 3)}" y="{base - 24}" width="10" height="9" fill="none" stroke="#000" stroke-width=".6" opacity=".4"/>'
    o += f'<path d="M{F(dx - 6)} {base}h28v-3h-28z" fill="#8a8078"/><path d="M{F(dx - 6)} {base - 3}v-10M{F(dx + 22)} {base - 3}v-10M{F(dx - 6)} {base - 13}h28" stroke="#1a1a1a" stroke-width="1"/>'
    return o


def bike(x, y, s, col, dark):
    st = "#1a1a1a"
    o = (f'<circle cx="{F(x)}" cy="{F(y)}" r="{F(6 * s)}" fill="none" stroke="{st}" stroke-width="{F(1 * s)}"/><circle cx="{F(x + 16 * s)}" cy="{F(y)}" r="{F(6 * s)}" fill="none" stroke="{st}" stroke-width="{F(1 * s)}"/>'
         f'<path d="M{F(x)} {F(y)}l{F(6 * s)} {F(-9 * s)}h{F(8 * s)}l{F(2 * s)} {F(9 * s)}M{F(x + 6 * s)} {F(y - 9 * s)}l{F(2 * s)} {F(9 * s)}l{F(6 * s)} {F(-9 * s)}" stroke="{col}" stroke-width="{F(1.4 * s)}" fill="none"/>'
         f'<path d="M{F(x + 5 * s)} {F(y - 11 * s)}h{F(4 * s)}M{F(x + 14 * s)} {F(y - 9 * s)}l{F(1 * s)} {F(-4 * s)}h{F(3 * s)}" stroke="{st}" stroke-width="{F(1.4 * s)}" stroke-linecap="round"/>')
    return o


def nl_flag(x, y, s, i):
    d0 = f"M{F(x)} {F(y)}q{F(7 * s)} {F(-2.4 * s)} {F(13 * s)} 0t{F(13 * s)} 0v{F(16 * s)}q{F(-7 * s)} {F(2.4 * s)} {F(-13 * s)} 0t{F(-13 * s)} 0z"
    d1 = f"M{F(x)} {F(y)}q{F(7 * s)} {F(2.4 * s)} {F(13 * s)} 0t{F(13 * s)} 0v{F(16 * s)}q{F(-7 * s)} {F(-2.4 * s)} {F(-13 * s)} 0t{F(-13 * s)} 0z"
    o = f'<path d="M{F(x)} {F(y - 3)}l{F(-12 * s)} {F(40 * s)}" stroke="#d8d0c0" stroke-width="1.8"/><circle cx="{F(x)}" cy="{F(y - 3)}" r="1.6" fill="#d9a233"/>'
    m = f'<clipPath id="fl{i}"><path d="{d0}"><animate attributeName="d" values="{d0};{d1};{d0}" dur="{2.2 + i * .3:.1f}s" repeatCount="indefinite"/></path></clipPath>'
    m = m + (f'<g clip-path="url(#fl{i})"><rect x="{F(x)}" y="{F(y - 4)}" width="{F(26 * s)}" height="{F(9.4 * s)}" fill="#ae1c28"/><rect x="{F(x)}" y="{F(y + 5.4 * s - 4)}" width="{F(26 * s)}" height="{F(5.4 * s)}" fill="#fff"/>'
          f'<rect x="{F(x)}" y="{F(y + 10.8 * s - 4)}" width="{F(26 * s)}" height="{F(10 * s)}" fill="#21468b"/><rect x="{F(x)}" y="{F(y - 4)}" width="{F(26 * s)}" height="{F(24 * s)}" fill="url(#flagshade)"/></g>')
    o += f'<path d="M{F(x + 1)} {F(y + 1)}q-3 10 1 22" stroke="{ORANGE}" stroke-width="3" fill="none"/>'
    return o + motion(m)


def boat(x, y, dark):
    hull = "#ff7a00" if not dark else "#e0670a"
    o = '<g><animateTransform attributeName="transform" type="translate" values="0 0;-70 1;0 0" dur="30s" repeatCount="indefinite"/>'
    o += f'<path d="M{x - 104} {y}h208q-6 22-30 24h-150q-22-4-28-24z" fill="{hull}"/><path d="M{x - 104} {y}h208" stroke="#fff" stroke-width="2.4"/>'
    o += f'<path d="M{x - 98} {y + 8}h196" stroke="#000" stroke-width="1" opacity=".2"/><path d="M{x - 96} {y + 13}h190" stroke="#fff" stroke-width=".8" opacity=".35"/>'
    o += "".join(f'<rect x="{x - 90 + k * 26}" y="{y + 3}" width="10" height="4" rx="2" fill="#fff" opacity=".9"/>' for k in range(7))
    # crowd on the deck, a speaker, a big orange flag, balloons
    shirts = [ORANGE, "#ff9b2e", "#ffffff", ORANGE, "#21468b", "#ff8a1a", ORANGE, "#ffb04a"]
    for k in range(8):
        o += person(x - 84 + k * 23, y + 2, 34 + (k % 3) * 2, shirts[k], ["#2a2a3a", "#3a4a6a", "#e8e0d0"][k % 3], SKINS[k % 6], HAIRS[k % 6],
                    arm=["up", "wave", "down", "both"][k % 4], flag=["#ae1c28", "#fff", "#21468b"] if k == 3 else None,
                    hair_style=["short", "long", "cap", "bun"][k % 4], accent=ORANGE, dress=(k == 5))
    o += f'<rect x="{x + 76}" y="{y - 18}" width="12" height="18" fill="#1a1a1a"/><circle cx="{x + 82}" cy="{y - 12}" r="3.4" fill="#3a3a3a"/><circle cx="{x + 82}" cy="{y - 4}" r="2" fill="#3a3a3a"/>'
    o += f'<path d="M{x + 96} {y}v-46" stroke="#d8d0c0" stroke-width="1.6"/>' + f'<g>{sway(x + 96, y - 46, 4, 2.4)}<path d="M{x + 96} {y - 46}q12 4 22 0v14q-10 4-22 0z" fill="{ORANGE}"/></g>'
    for k, c in enumerate([ORANGE, "#ffffff", ORANGE]):
        bx = x - 100 + k * 7
        o += (f'<path d="M{x - 100} {y}q{k * 3 - 3} -20 {bx - x + 100 - 2} -34" stroke="#fff" stroke-width=".5" fill="none"/>'
              f'<ellipse cx="{bx}" cy="{y - 40 - k * 4}" rx="6" ry="7.4" fill="{c}"/><ellipse cx="{bx - 2}" cy="{y - 43 - k * 4}" rx="1.6" ry="2.4" fill="#fff" opacity=".5"/>')
    # bow wave
    o += f'<path d="M{x - 112} {y + 18}q10-6 20 0q-10 2-20 0z" fill="#fff" opacity=".6"/>'
    o += "</g>"
    return motion(o)


def flea_market(dark):
    """Vrijmarkt: blankets on the quay with second-hand things and their sellers."""
    o = ""
    items = [("#d84a3a", "#3a6ac8"), ("#e8d0a0", "#2a8a5a"), ("#5a8ac8", ORANGE), ("#f0c040", "#8a3a6a")]
    for k, (cloth, thing) in enumerate(items):
        x = 300 + k * 108
        o += f'<path d="M{x} 356h62l8 12h-78z" fill="{cloth}"/><path d="M{x} 356h62l8 12h-78z" fill="none" stroke="#fff" stroke-width=".6" stroke-dasharray="2 2" opacity=".7"/>'
        o += (f'<rect x="{x + 6}" y="350" width="10" height="8" fill="{thing}"/><rect x="{x + 20}" y="353" width="14" height="4" fill="#f4f0e6"/>'
              f'<path d="M{x + 40} 356q4-10 8 0z" fill="#8a6a4a"/><rect x="{x + 52}" y="348" width="4" height="10" fill="#3a3a3a"/>')
        o += "".join(f'<rect x="{x + 22 + j * 3}" y="{349 - j}" width="10" height="2" fill="{["#c84a3a", "#2a5a8a", "#e8c45a"][j]}"/>' for j in range(3))
        o += person(x - 8, 368, 34, [ORANGE, "#ffffff", "#ff9b2e", ORANGE][k], "#2a2a3a", SKINS[(k * 2) % 6], HAIRS[k % 5], arm="wave" if k % 2 else "down",
                    hair_style=["long", "short", "cap", "bun"][k], accent=ORANGE)
    o += f'<rect x="608" y="338" width="34" height="18" fill="#f4f0e6"/><path d="M608 338l17-10 17 10" fill="{ORANGE}"/><path d="M614 346h22" stroke="#2a2a2a" stroke-width="1"/>'
    return o


def kingsday(dark):
    defs = lin("sky", [(0, "#8fc4ee"), (.6, "#c6e1f6"), (1, "#eef6fc")] if not dark else [(0, "#141236"), (.55, "#3a2452"), (1, "#8a4a48")])
    defs += lin("water", [(0, "#5a8aa6"), (.3, "#3e6e8a"), (1, "#2a5068")] if not dark else [(0, "#3a2a40"), (.3, "#1e2240"), (1, "#0e1428")])
    defs += ('<linearGradient id="flagshade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset=".5" stop-color="#000" stop-opacity=".15"/>'
             '<stop offset="1" stop-color="#fff" stop-opacity=".1"/></linearGradient>')
    defs += litgrad()
    o = sky()
    if dark:
        o += stars(40, 23, "#fff", 140)
    else:
        o += cloud(540, 60, 1.2, "#ffffff", .95, 26, 90) + cloud(240, 90, .9, "#ffffff", .9, -24, 100) + cloud(690, 130, .7, "#ffffff", .9, 16, 80)
    houses = [(296, 52, 158, "bell"), (348, 46, 176, "step"), (394, 54, 146, "neck"), (448, 50, 182, "step"), (498, 58, 156, "bell"), (556, 48, 172, "neck"),
              (604, 56, 188, "step"), (660, 62, 160, "bell")]
    bricks = ["#8a3a2a", "#a24a32", "#6a4a3a", "#3a3a3a", "#9a5a3a", "#5a3a2a", "#7a2a22", "#4a4a52"]
    if dark:
        bricks = [blend(c, "#100818", .55) for c in bricks]
    trim = "#f4efe6" if not dark else "#bfb8ae"
    row = ""
    for k in range(-2, 7):
        x = -50 + k * 50
        row += canal_house(x, 330, 48, 120 + (k * 13) % 34, ["bell", "step", "neck"][k % 3], bricks[k % 8], trim, dark, k + 30)
    for k, (x, w, h, g) in enumerate(houses):
        row += canal_house(x, 330, w, h, g, bricks[k], trim, dark, k)
    o += row
    # trees along the quay
    leaf = ["#2e5a2a", "#3a6e32", "#4a8040", "#5e9450", "#7aaa62"] if not dark else ["#0e1a14", "#14241a", "#1a2e20", "#223826", "#2a4430"]
    o += tree(470, 336, 120, "#4a3a2a", "#6a5a44", leaf, 12, depth=5, leaves_per=7)
    # bunting, flags, night lights
    o += bunting(296, 150, 730, 150, 18, 18, [ORANGE, "#ffffff", ORANGE, "#21468b", "#ae1c28"], "#5a4a3a", 11)
    o += bunting(-48, 196, 296, 190, 14, 13, [ORANGE, "#ff9b2e", "#ffffff"], "#5a4a3a", 10)
    for k, x in enumerate([336, 540, 646]):
        o += nl_flag(x + 12, 204 + k * 6, 1.1, k)
    if dark:
        o += fairy(296, 104, 730, 98, 14, 26, "#3a2a20", ["#ffcb5a", "#ff8a3a"], True, .9)
        o += fairy(-48, 140, 296, 136, 10, 16, "#3a2a20", ["#ffcb5a", "#ff8a3a"], True, .9)
    # quay: cobbled edge, bikes on the railing, flea market
    o += f'<rect x="-360" y="330" width="1080" height="40" fill="{"#8a7e72" if not dark else "#2a2426"}"/>'
    o += cobbles(331, 366, -360, 720, "#8a7e72" if not dark else "#2a2426", "#6a6058" if not dark else "#1e1a1c", 5)
    o += '<path d="M-360 370h1080" stroke="#4a4038" stroke-width="3"/><path d="M-360 366h1080" stroke="#1a1a1a" stroke-width="1"/>' + "".join(f'<path d="M{-48 + k * 20} 366v-10" stroke="#1a1a1a" stroke-width="1"/>' for k in range(39))
    for k, x in enumerate([-30, 0, 30, 140, 170, 230]):
        o += bike(x, 362, 1, ["#2a2a2a", "#7a2a2a", "#2a4a7a", ORANGE, "#2a2a2a", "#5a7a4a"][k], dark)
    o += flea_market(dark)
    # canal: reflections of the houses (flipped, faded), ripples, the boat
    o += '<rect x="-360" y="370" width="1080" height="110" fill="url(#water)"/>'
    # reflections of the facades: soft vertical streaks in their colours
    o += "".join(f'<rect x="{x}" y="372" width="{w}" height="{F(40 + (k * 13) % 30)}" fill="{bricks[k]}" opacity=".28"/>' for k, (x, w, _h, _g) in enumerate(houses))
    for k in range(26):
        y = 376 + k * 4.2
        o += motion(f'<path d="M{-48 + k * 37 % 140} {y:.1f}h{40 + k * 13 % 60}M{300 + k * 53 % 340} {y + 2:.1f}h{30 + k * 7 % 50}" stroke="{ORANGE if k % 4 == 0 else "#c8dcea"}" stroke-width="1.2" opacity=".5">'
              f'<animate attributeName="opacity" values=".5;.12;.5" dur="{3 + k % 4}s" repeatCount="indefinite"/></path>')
    o += boat(560, 428, dark)
    # orange tulips in a planter in front
    for k in range(12):
        x = 300 + k * 13
        o += (f'<path d="M{x} 470v-14" stroke="#3a7a3a" stroke-width="1.6"/><path d="M{x} 466q-6-4-4-10" stroke="#3a7a3a" stroke-width="2" fill="none"/>'
              f'<path d="M{x - 4.4} 456q0-9 4.4-9t4.4 9q-4.4 3-8.8 0z" fill="{ORANGE if k % 3 else "#ffb04a"}"/><path d="M{x} 447v8" stroke="#c85a00" stroke-width=".6"/>')
    o += '<rect x="294" y="468" width="160" height="12" fill="#7a5a3a"/><path d="M294 468h160" stroke="#9a7a5a" stroke-width="1.4"/>'
    return svg(o, defs)


# --------------------------------------------------------------------------------------------- s_pride
RAINBOW = ["#e40303", "#ff8c00", "#ffed00", "#008026", "#004dff", "#750787"]


def flag(x, y, w, h, i, colors=RAINBOW, pole=3.4):
    band = h / len(colors)
    d0 = f"M{F(x)} {F(y)}q{F(w / 4)} {F(-h * .12)} {F(w / 2)} 0t{F(w / 2)} 0v{F(h)}q{F(-w / 4)} {F(h * .12)} {F(-w / 2)} 0t{F(-w / 2)} 0z"
    d1 = f"M{F(x)} {F(y)}q{F(w / 4)} {F(h * .12)} {F(w / 2)} 0t{F(w / 2)} 0v{F(h)}q{F(-w / 4)} {F(-h * .12)} {F(-w / 2)} 0t{F(-w / 2)} 0z"
    o = f'<path d="M{F(x)} {F(y - 4)}v{F(h * pole)}" stroke="#8a8a8a" stroke-width="2"/><path d="M{F(x + .6)} {F(y - 4)}v{F(h * pole)}" stroke="#fff" stroke-width=".6" opacity=".5"/><circle cx="{F(x)}" cy="{F(y - 5)}" r="2.2" fill="#c9a24a"/>'
    m = f'<clipPath id="pf{i}"><path d="{d0}"><animate attributeName="d" values="{d0};{d1};{d0}" dur="{2.4 + i * .3:.1f}s" repeatCount="indefinite"/></path></clipPath>'
    m += f'<g clip-path="url(#pf{i})">' + "".join(f'<rect x="{F(x)}" y="{F(y - 8 + k * band + (8 if k else 0))}" width="{F(w)}" height="{F(band + (8 if k in (0, len(colors) - 1) else .4))}" fill="{c}"/>' for k, c in enumerate(colors))
    m += f'<rect x="{F(x)}" y="{F(y - 8)}" width="{F(w)}" height="{F(h + 16)}" fill="url(#fold)"/></g>'
    return o + motion(m)


def tower(x, base, w, h, glass, frame, dark, seed, rainbow=False):
    r = random.Random(seed)
    o = f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{glass}"/>'
    o += f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="url(#glassref)"/>'
    o += f'<rect x="{x}" y="{base - h}" width="{F(w * .2)}" height="{h}" fill="#000" opacity=".15"/>'
    floors = int(h // 9)
    d = "".join(f"M{x} {base - h + k * 9}h{w}" for k in range(floors + 1))
    d += "".join(f"M{F(x + k * w / 6)} {base - h}v{h}" for k in range(1, 6))
    o += f'<path d="{d}" stroke="{frame}" stroke-width=".7"/>'
    if dark:
        lit = "".join(f"M{F(x + c * w / 6 + .8)} {base - h + k * 9 + .8:.0f}h{F(w / 6 - 1.6)}v7h{F(-(w / 6 - 1.6))}z" for k in range(floors) for c in range(6) if r.random() < .3)
        o += f'<path d="{lit}" fill="#ffd27a" opacity=".85"/>'
    if rainbow:
        for k, c in enumerate(RAINBOW):
            o += f'<rect x="{x + 3}" y="{base - h + 14 + k * 24}" width="{w - 6}" height="18" fill="{c}" opacity="{.9 if dark else .75}"/>'
    o += f'<rect x="{x - 2}" y="{base - h - 4}" width="{w + 4}" height="4" fill="{frame}"/>'
    return o


def balloon_arch(cx, base, rad):
    """A rainbow arch of balloon clusters: one cluster symbol per colour, placed along the arch."""
    o = "<defs>" + "".join(
        f'<symbol id="bl{i}" overflow="visible">'
        + "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="{rr}" ry="{F(rr * 1.08)}" fill="{c}"/><ellipse cx="{F(dx - rr * .35)}" cy="{F(dy - rr * .4)}" rx="{F(rr * .22)}" ry="{F(rr * .32)}" fill="#fff" opacity=".5"/>'
                  for dx, dy, rr in ((-4.5, -2, 8.4), (4.5, 2, 8), (0, 4, 7.4), (0, -5, 7)))
        + '<path d="M-12 6q12 8 24 0" stroke="#000" stroke-width="5" opacity=".08" fill="none"/></symbol>' for i, c in enumerate(RAINBOW)) + "</defs>"
    n = 40
    for k in range(n):
        a = math.pi - k * math.pi / (n - 1)
        o += f'<use href="#bl{min(5, k * 6 // n)}" x="{F(cx + rad * math.cos(a))}" y="{F(base - rad * math.sin(a) * 1.08)}"/>'
    for sx in (-1, 1):
        o += f'<rect x="{F(cx + sx * rad - 10)}" y="{base - 2}" width="20" height="8" fill="#6a6a6a"/>'
    return o


def float_truck(x, y, dark):
    o = '<g><animateTransform attributeName="transform" type="translate" values="0 0;-24 0;0 0" dur="24s" repeatCount="indefinite"/>'
    o += f'<rect x="{x}" y="{y - 36}" width="150" height="30" fill="#f4f4f4"/>'
    for k, c in enumerate(RAINBOW):
        o += f'<rect x="{x}" y="{y - 36 + k * 5}" width="150" height="5" fill="{c}"/>'
    o += "".join(f'<path d="M{x + k * 10} {y - 6}q5 6 10 0" fill="{RAINBOW[k % 6]}"/>' for k in range(15))
    o += f'<path d="M{x + 150} {y - 30}h26l12 14v10h-38z" fill="#e8e8ee"/><path d="M{x + 156} {y - 26}h18l8 10h-26z" fill="#8ab0d0"/>'
    for wx in (x + 24, x + 120, x + 168):
        o += f'<circle cx="{wx}" cy="{y}" r="7.6" fill="#1a1a1a"/><circle cx="{wx}" cy="{y}" r="3.2" fill="#8a8a8a"/>'
    # dancers on the float, a speaker, small flags on poles
    for k in range(5):
        o += person(x + 14 + k * 28, y - 36, 38, RAINBOW[(k * 2) % 6], ["#1a1a2a", "#f4f4f4"][k % 2], SKINS[(k + 2) % 6], HAIRS[(k + 1) % 6],
                    arm=["both", "up", "wave", "both", "up"][k], hair_style=["long", "short", "bun", "cap", "short"][k], accent="#ff4fa0", dress=(k == 2))
    o += f'<rect x="{x + 2}" y="{y - 56}" width="10" height="20" fill="#1a1a1a"/><circle cx="{x + 7}" cy="{y - 49}" r="3" fill="#4a4a4a"/>'
    o += "</g>"
    return motion(o)


def crowd_sign(hx, hy, s, c, txt_col):
    return (f'<path d="M{F(hx)} {F(hy)}v{F(-10 * s)}" stroke="#8a6a4a" stroke-width="{F(1 * s)}"/>'
            f'<rect x="{F(hx - 9 * s)}" y="{F(hy - 22 * s)}" width="{F(18 * s)}" height="{F(12 * s)}" fill="{c}"/>'
            f'<path d="M{F(hx)} {F(hy - 13 * s)}c{F(-4 * s)} {F(-3 * s)} {F(-3 * s)} {F(-7 * s)} 0 {F(-5 * s)}c{F(3 * s)} {F(-2 * s)} {F(4 * s)} {F(2 * s)} 0 {F(5 * s)}z" fill="{txt_col}"/>')


def pride(dark):
    defs = lin("sky", [(0, "#7fb8ee"), (.6, "#b8daf6"), (1, "#e8f3fb")] if not dark else [(0, "#0a0a24"), (.6, "#1e1640"), (1, "#3a2050")])
    defs += ('<linearGradient id="fold" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".12"/><stop offset=".4" stop-color="#fff" stop-opacity=".12"/>'
             '<stop offset=".7" stop-color="#000" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity=".08"/></linearGradient>')
    defs += ('<linearGradient id="glassref" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset=".4" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset=".6" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    o = sky()
    if dark:
        o += stars(40, 29, "#fff", 120)
        # searchlight beams crossing the sky in rainbow colours
        for k, c in enumerate(RAINBOW):
            x0 = 480 + k * 40
            o += motion(f'<path d="M{x0} 330L{x0 - 80 + k * 30} -10h18z" fill="{c}" opacity=".12">'
                  f'<animateTransform attributeName="transform" type="rotate" values="-12 {x0} 330;12 {x0} 330;-12 {x0} 330" dur="{9 + k}s" repeatCount="indefinite"/></path>')
    else:
        o += cloud(470, 60, 1.0, "#ffffff", .95, 24, 80) + cloud(670, 110, .8, "#ffffff", .9, -18, 90) + cloud(220, 80, .7, "#ffffff", .9, 18, 90)
    # skyline: towers of different heights, one lit in rainbow bands
    glass = ["#8ea8c4", "#a2b4c8", "#7a96b4", "#b0bfd0"] if not dark else ["#161a36", "#1c1e3a", "#12162e", "#20203e"]
    frame = "#6a7e96" if not dark else "#262a4a"
    for k in range(17):
        x = -60 + k * 46
        h = 90 + (k * 47) % 120
        o += tower(x, 330, 42, h, glass[k % 4], frame, dark, k)
    o += tower(600, 330, 60, 260, glass[1], frame, dark, 99, rainbow=True)
    o += '<path d="M630 70v-30" stroke="#9a9a9a" stroke-width="2"/>' + motion('<circle cx="630" cy="38" r="2" fill="#ff4a4a"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>')
    o += haze(260, 330, "#e8f3fb" if not dark else "#3a2050", .35)
    # sidewalk with trees, avenue with a rainbow crosswalk
    leaf = ["#2e5a2a", "#3a6e32", "#4a8040", "#5e9450", "#7aaa62"] if not dark else ["#0e1a14", "#14241a", "#1a2e20", "#223826", "#2a4430"]
    o += f'<rect x="-360" y="330" width="1080" height="18" fill="{"#c8c4bc" if not dark else "#2a2836"}"/><path d="M-360 348h1080" stroke="#8a8680" stroke-width="2"/>'
    o += tree(450, 336, 96, "#4a3a2a", "#6a5a44", leaf, 3, depth=5, leaves_per=8)
    o += tree(712, 336, 100, "#4a3a2a", "#6a5a44", leaf, 4, depth=5, leaves_per=8)
    road = "#8f959c" if not dark else "#24242e"
    o += f'<rect x="-360" y="348" width="1080" height="132" fill="{big(road)}"/>'
    o += "".join(f'<path d="M{-48 + k * 64} 412h34" stroke="#fff" stroke-width="3" opacity=".7"/>' for k in range(13))
    for k, c in enumerate(RAINBOW):
        o += f'<path d="M{506 + k * 30} 352h26l{18 + k * 2} 126h-30z" fill="{c}" opacity=".9"/>'
    o += balloon_arch(570, 404, 124)
    o += float_truck(300, 400, dark)
    for k, (x, y) in enumerate([(468, 168), (706, 186), (540, 110)]):
        o += flag(x, y, 48, 32, k)
    o += flag(652, 214, 36, 24, 3, ["#5bcefa", "#f5a9b8", "#ffffff", "#f5a9b8", "#5bcefa"])
    # the crowd along the kerb: signs, small flags, people waving
    r = random.Random(31)
    for k in range(18):
        x = 300 + k * 24 + r.uniform(-5, 5)
        foot = 452 + (k % 3) * 8
        hold = None
        if k % 5 == 1:
            col = RAINBOW[k % 6]
            hold = (lambda c: lambda hx, hy, s: crowd_sign(hx, hy, s, "#ffffff", c))(col)
        o += person(x, foot, 46 + r.uniform(-4, 8), RAINBOW[k % 6] if k % 3 else ["#f4f4f4", "#2a2a3a", "#ff4fa0"][k % 3], ["#2a2a3a", "#3a4a6a", "#efefef", "#6a4a3a"][k % 4],
                    SKINS[k % 6], HAIRS[(k * 3) % 7], arm=["up", "down", "wave", "both"][k % 4] if not hold else "up", flag=RAINBOW if k % 4 == 0 else None,
                    dress=(k % 5 == 2), hair_style=["short", "long", "bun", "cap", "short", "long"][k % 6], accent=RAINBOW[(k + 3) % 6], hold=hold)
    conf = [f'<rect width="3" height="6" fill="{c}"/>' for c in RAINBOW]
    o += "".join(falling(conf[k % 6], r.uniform(-40, 720), r.uniform(-60, 60), r.uniform(9, 15), r.uniform(0, 14)) for k in range(36))
    return svg(o, defs)


# --------------------------------------------------------------------------------------------- s_wedding
def rose(x, y, s, c, shade):
    return (f'<circle cx="{F(x)}" cy="{F(y)}" r="{F(4.6 * s)}" fill="{c}"/>'
            f'<path d="M{F(x - 3.4 * s)} {F(y + .4 * s)}q{F(3.4 * s)} {F(-4.4 * s)} {F(6.8 * s)} 0M{F(x - 2 * s)} {F(y - 1.4 * s)}q{F(2 * s)} {F(-2.4 * s)} {F(4 * s)} 0M{F(x - 1 * s)} {F(y + 2 * s)}q{F(2 * s)} {F(1 * s)} {F(3 * s)} {F(-1 * s)}" '
            f'stroke="{shade}" stroke-width="{F(.7 * s)}" fill="none"/>')


def arch(cx, base, dark):
    wood = "#f2ece2" if not dark else "#cfc6b6"
    leaf = ["#5a8a4a", "#3f6e38", "#7aa25a", "#2f5a2a"] if not dark else ["#2e4a2a", "#24381f", "#3a5a32", "#1c2c18"]
    flowers = [("#ffffff", "#e0c8cc"), ("#f6c8d0", "#d9a0aa"), ("#f2e2c8", "#d8c0a0"), ("#e8a0b4", "#c87890")]
    o = (f'<path d="M{cx - 74} {base}V{base - 150}q0-62 74-66q74 4 74 66V{base}" stroke="{wood}" stroke-width="8" fill="none"/>'
         f'<path d="M{cx - 74} {base}V{base - 150}q0-62 74-66" stroke="#000" stroke-width="2" fill="none" opacity=".1" transform="translate(3 0)"/>'
         f'<path d="M{cx - 62} {base}V{base - 150}q0-50 62-54q62 4 62 54V{base}" stroke="{wood}" stroke-width="3" fill="none" opacity=".85"/>')
    o += "".join(f'<path d="M{cx + sx * 74} {base - 20 - k * 26}h{-sx * 12}" stroke="{wood}" stroke-width="2"/>' for sx in (-1, 1) for k in range(6))
    r = random.Random(41)
    pts = []
    for k in range(62):
        t = k / 61
        if t < .28:
            x, y = cx - 70, base - 30 - t / .28 * 120
        elif t > .72:
            x, y = cx + 70, base - 30 - (1 - t) / .28 * 120
        else:
            a = math.pi - (t - .28) / .44 * math.pi
            x, y = cx + 70 * math.cos(a), base - 150 - 60 * math.sin(a)
        dens = 1 if .2 < t < .8 else .55
        if r.random() > dens:
            continue
        pts.append((x + r.uniform(-11, 11), y + r.uniform(-8, 8)))
    for x, y in pts:
        o += f'<ellipse cx="{F(x)}" cy="{F(y)}" rx="7" ry="3.6" fill="{r.choice(leaf)}" transform="rotate({r.randint(0, 180)} {F(x)} {F(y)})"/>'
    for x, y in pts[::2]:
        c, sh = r.choice(flowers)
        o += rose(x + r.uniform(-3, 3), y + r.uniform(-3, 3), r.uniform(1.1, 1.7), c, sh)
    # hanging eucalyptus trails and baby's breath
    for k in range(10):
        a = math.pi * (.25 + k * .05)
        x, y = cx + 70 * math.cos(a), base - 150 - 60 * math.sin(a)
        ln = r.uniform(20, 46)
        o += f'<path d="M{F(x)} {F(y)}q{F(r.uniform(-6, 6))} {F(ln / 2)} {F(r.uniform(-4, 4))} {F(ln)}" stroke="{leaf[0]}" stroke-width="1" fill="none"/>'
        o += "".join(f'<circle cx="{F(x + r.uniform(-4, 4))}" cy="{F(y + j * ln / 6)}" r="2" fill="{leaf[2]}"/>' for j in range(1, 6))
    o += "".join(f'<circle cx="{F(x + r.uniform(-10, 10))}" cy="{F(y + r.uniform(-10, 10))}" r=".9" fill="#fff"/>' for x, y in pts for _ in range(2))
    # chiffon drape
    op = .7 if not dark else .45
    o += (f'<path d="M{cx - 74} {base - 170}q-16 80 10 170h8q-18-90-6-170z" fill="#fff" opacity="{op * .8}"/>'
          f'<path d="M{cx + 74} {base - 170}q16 80-10 170h-8q18-90 6-170z" fill="#fff" opacity="{op * .8}"/>')
    return o


def couple(cx, base, dark):
    skin_b, skin_g = SKINS[0], SKINS[2]
    o = ""
    bx = cx - 16
    # bride: long veil, fitted bodice, full lace skirt with a train, bouquet
    o += f'<path d="M{bx - 2} {base - 72}q-20 34-30 72h26q-2-40 6-66z" fill="#fff" opacity=".55"/>'
    o += f'<path d="M{bx - 7} {base - 48}h14q6 22 22 48h-58q14-24 22-48z" fill="#fdfcf8"/>'
    o += f'<path d="M{bx - 7} {base - 48}q-12 30-22 48h10q6-26 12-48z" fill="#000" opacity=".06"/>'
    o += "".join(f'<path d="M{F(bx - 22 + k * 6)} {base - 2}q3 -4 6 0" stroke="#e8e2d6" stroke-width=".8" fill="none"/>' for k in range(8))
    o += "".join(f'<path d="M{F(bx - 4 + k * 3)} {base - 46}q{F((k - 1) * 4)} 20 {F((k - 1) * 9)} 44" stroke="#ece6da" stroke-width=".6" fill="none"/>' for k in range(4))
    o += f'<path d="M{bx - 6} {base - 64}q6-3 12 0l1 16h-14z" fill="#fdfcf8"/><path d="M{bx - 6} {base - 50}h12" stroke="#e0d0b0" stroke-width="1.6"/>'
    o += f'<path d="M{bx - 6} {base - 62}l-4 14" stroke="{skin_b}" stroke-width="2.8" stroke-linecap="round"/><path d="M{bx + 6} {base - 62}l6 12" stroke="{skin_b}" stroke-width="2.8" stroke-linecap="round"/>'
    o += f'<rect x="{bx - 1.5}" y="{base - 68}" width="3" height="4" fill="{skin_b}"/><ellipse cx="{bx}" cy="{base - 72}" rx="5" ry="6" fill="{skin_b}"/>'
    o += f'<circle cx="{bx - 1.8}" cy="{base - 71.6}" r=".6" fill="#2a1a14"/><circle cx="{bx + 1.8}" cy="{base - 71.6}" r=".6" fill="#2a1a14"/><path d="M{bx - 1.4} {base - 69}q1.4 1 2.8 0" stroke="#a83a3a" stroke-width=".6" fill="none"/>'
    o += f'<path d="M{bx - 5.6} {base - 71}q0-9 5.6-9t5.6 8q0 6 2 10q-4 2-6-2q-1-6-1.6-8q-3 0-5.6 1z" fill="#6a3a1a"/><circle cx="{bx + 4}" cy="{base - 78}" r="2.6" fill="#6a3a1a"/>'
    o += f'<path d="M{bx - 4} {base - 79}q4-3 8 0" stroke="#fff" stroke-width="1.6" fill="none"/>'
    for dx, dy, c in [(12, -50, "#f2b8c6"), (16, -48, "#fff"), (9, -47, "#f6d8a8"), (13, -45, "#e8a0b4"), (17, -52, "#fff")]:
        o += rose(bx + dx, base + dy, .7, c, "#c88a98")
    o += f'<path d="M{bx + 13} {base - 43}l-1 10M{bx + 14} {base - 43}l2 9" stroke="#3f6e38" stroke-width="1.2"/><path d="M{bx + 10} {base - 44}q4 8 10 0" stroke="#fff" stroke-width="1" fill="none"/>'
    # groom: dark suit with lapels, white shirt, bow tie, boutonniere, polished shoes
    gx = cx + 16
    suit = "#2a2e3a" if not dark else "#1a1d26"
    o += person(gx, base, 68, suit, suit, skin_g, HAIRS[0], shoes="#0a0a0a")
    s = 68 / 60
    o += f'<path d="M{F(gx - 3)} {F(base - 45.5 * s)}l3 {F(12 * s)} 3-{F(12 * s)}z" fill="#fff"/><path d="M{F(gx - 3)} {F(base - 45 * s)}l-2 {F(10 * s)}l5-{F(4 * s)}zM{F(gx + 3)} {F(base - 45 * s)}l2 {F(10 * s)}l-5-{F(4 * s)}z" fill="#3a3f4e"/>'
    o += f'<path d="M{F(gx - 3)} {F(base - 44.6 * s)}l3 1.4 3-1.4v3l-3-1.4-3 1.4z" fill="#111"/><circle cx="{F(gx - 5)}" cy="{F(base - 40 * s)}" r="1.6" fill="#f2b8c6"/>'
    o += "".join(f'<circle cx="{F(gx)}" cy="{F(base - (36 - k * 4) * s)}" r=".6" fill="#111"/>' for k in range(3))
    # holding hands
    o += f'<path d="M{F(gx - 7 * s)} {F(base - 38 * s)}Q{F(gx - 14)} {F(base - 30)} {F(bx + 9)} {F(base - 50)}" stroke="{suit}" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
    return o


def chair_back(x, y, sc, col):
    """A chiavari chair seen from behind: frame, top rails and three spindles, in one path."""
    d = (f"M{F(x - 6 * sc)} {F(y)}v{F(-18 * sc)}h{F(12 * sc)}v{F(18 * sc)}M{F(x - 6 * sc)} {F(y - 9 * sc)}h{F(12 * sc)}M{F(x - 6 * sc)} {F(y - 12 * sc)}h{F(12 * sc)}"
         + "".join(f"M{F(x - 6 * sc + k * 3 * sc)} {F(y - 18 * sc)}v{F(6 * sc)}" for k in range(1, 4)))
    return f'<path d="{d}" stroke="{col}" stroke-width="{F(1.2 * sc)}" fill="none"/>'


def guests(dark):
    o = ""
    seat = "#f4efe6" if not dark else "#cfc8bd"
    r = random.Random(8)
    tops = ["#5a6a8a", "#c88aa0", "#3a3a4a", "#8aa0b8", "#d8b878", "#6a4a5a", "#4a6a5a", "#e8d8c8"]
    hats = [None, None, "#e8b8c8", None, None, "#4a5a7a", None, None]
    for row in range(4):
        y = 404 + row * 20
        sc = 1 + row * .16
        for side in (-1, 1):
            for c in range(4):
                x = 560 + side * (36 + c * 23) * sc
                occupied = r.random() < .75
                if occupied:
                    o += back_person(x, y - 4 * sc, 22 * sc, r.choice(tops), r.choice(HAIRS[:5]), r.choice(SKINS), r.choice(hats))
                o += chair_back(x, y, sc, seat)
            # bows and posies on the aisle chairs
            x = 560 + side * 30 * sc
            o += (f'<path d="M{F(x)} {F(y - 18 * sc)}l-4 4h8z" fill="#fff" opacity=".9"/>'
                  f'' + rose(x, y - 20 * sc, 1.2, "#f6c8d0", "#d9a0aa") + f'<path d="M{F(x)} {F(y - 16 * sc)}q-2 8-4 12M{F(x)} {F(y - 16 * sc)}q2 8 4 12" stroke="#fff" stroke-width="1" fill="none"/>')
    return o


def manor(x, base, dark):
    wall, roof, trim = ("#e8e0d2", "#5a6470", "#f8f4ec") if not dark else ("#3a3a48", "#1a1e28", "#5a5a6a")
    o = f'<rect x="{x}" y="{base - 44}" width="120" height="44" fill="{wall}"/><path d="M{x - 6} {base - 44}l12-20h96l12 20z" fill="{roof}"/>'
    o += f'<rect x="{x + 46}" y="{base - 64}" width="28" height="20" fill="{wall}"/><path d="M{x + 42} {base - 64}l18-14 18 14z" fill="{roof}"/>'
    o += f'<path d="M{x + 18} {base - 76}v14h6v-14zM{x + 96} {base - 76}v14h6v-14z" fill="{roof}"/>'
    for k in range(8):
        lit = dark and k % 3 != 1
        o += f'<rect x="{x + 6 + k * 14.4}" y="{base - 36}" width="7" height="11" fill="{"#ffc861" if lit else "#7a8a9a"}"/><rect x="{x + 6 + k * 14.4}" y="{base - 18}" width="7" height="11" fill="{"#ffc861" if dark else "#7a8a9a"}"/>'
    o += f'<path d="M{x} {base - 22}h120" stroke="{trim}" stroke-width="1.4"/>'
    return o


def wedding(dark):
    defs = lin("sky", [(0, "#c4def2"), (.6, "#e6eef4"), (1, "#f8eee2")] if not dark else [(0, "#0e1428"), (.5, "#24244a"), (1, "#6a3e54")])
    defs += litgrad()
    o = sky() + FLAMES
    if dark:
        o += stars(80, 37, "#fff", 220)
    else:
        o += cloud(480, 56, 1.0, "#ffffff", .95, 22, 90) + cloud(690, 96, .8, "#ffffff", .9, -18, 80) + cloud(230, 80, .8, "#ffffff", .9, 14, 100)
    # rolling hills with vineyard rows and a manor on the crest
    o += ridge(250, 16, 7, 51, "#b8ccb4" if not dark else "#1c2630", op=.85)
    o += haze(250, 280, "#e6eef4" if not dark else "#24244a", .4)
    o += manor(110, 272, dark)
    o += ridge(276, 10, 9, 52, "#9cb88e" if not dark else "#18241e")
    o += "".join(f'<path d="M{-360 + k * 26} 300q60-14 140-10" stroke="{"#7a9a68" if not dark else "#142018"}" stroke-width="2.4" fill="none" stroke-dasharray="3 2"/>' for k in range(30))
    leaf_far = ["#4a7040", "#567c4a", "#628856", "#6e9460", "#80a470"] if not dark else ["#142218", "#18281c", "#1c2e20", "#203424", "#243a28"]
    o += treeline(lambda x: 300 + 4 * math.sin(x / 60), -360, 720, leaf_far[:4], 9, 10, 20)
    # two big trees framing the ceremony, fairy lights strung between them
    leaf = ["#2e5a2a", "#3a6e32", "#4a8040", "#5e9450", "#7aaa62"] if not dark else ["#0e1a14", "#14241a", "#1a2e20", "#223826", "#2a4430"]
    o += tree(430, 338, 150, "#5a4636", "#7a6450", leaf, 21, depth=5, leaves_per=6)
    o += tree(720, 338, 160, "#5a4636", "#7a6450", leaf, 22, depth=5, leaves_per=6)
    bulbs = ["#fff1c2"]
    for (y0, sag, n) in [(214, 36, 24), (240, 26, 20), (262, 20, 16)]:
        o += fairy(430, y0, 720, y0, sag, n, "#5a4a3a" if not dark else "#2a221c", bulbs, dark, .9)
    # lawn, aisle runner with petals
    o += f'<path d="M-360 330H720V480H-360z" fill="{big("#8fb878" if not dark else "#1e2e22")}"/>'
    o += grass(4, 334, 478, 260, ["#7aa868", "#9ac486", "#6a9858"] if not dark else ["#182818", "#223422", "#2a3e2a"], (4, 10))
    o += f'<path d="M548 336h24l44 144h-112z" fill="{"#f6f1e8" if not dark else "#cfc8bd"}" opacity=".95"/><path d="M548 336l-44 144M572 336l44 144" stroke="#fff" stroke-width="1.4" opacity=".6"/>'
    r = random.Random(43)
    o += "".join(f'<ellipse cx="{F(560 + r.uniform(-1, 1) * (10 + (y - 336) * .32))}" cy="{F(y)}" rx="2.2" ry="1.3" fill="{r.choice(["#f2a8b8", "#fff", "#e88aa4"])}" transform="rotate({r.randint(0, 180)} {F(560)} {F(y)})" opacity=".0"/>' for y in [])
    o += "".join(f'<path d="M{F(560 + r.uniform(-1, 1) * (10 + (y - 336) * .32))} {F(y)}l2.4 -1" stroke="{r.choice(["#f2a8b8", "#ffffff", "#e88aa4"])}" stroke-width="2" stroke-linecap="round"/>' for y in [r.uniform(340, 478) for _ in range(70)])
    o += arch(560, 338, dark)
    # officiant behind, couple under the arch
    o += person(560, 330, 54, "#5a5a6a", "#4a4a5a", SKINS[3], HAIRS[6], hair_style="short",
                hold=None)
    o += couple(560, 340, dark)
    o += guests(dark)
    # flower urns by day, lanterns with candles at night along the aisle
    for k, (x, y) in enumerate([(498, 362), (622, 362), (474, 430), (646, 430)]):
        if dark:
            o += (f'<path d="M{x - 7} {y}h14v-18l-3-4h-8l-3 4z" fill="#1a1a1a" opacity=".85"/><rect x="{x - 5}" y="{y - 17}" width="10" height="15" fill="#ffe8b0" opacity=".25"/>'
                  f'<rect x="{x - 2}" y="{y - 10}" width="4" height="8" fill="#fffaf0"/><path d="M{x - 7} {y - 22}l7-5 7 5" fill="#1a1a1a"/>')
            o += flame(x, y - 10.5, .8, k)
        else:
            o += f'<path d="M{x - 7} {y}h14l-2-12h-10z" fill="#efe8dc"/><path d="M{x - 9} {y - 12}h18" stroke="#d8d0c0" stroke-width="2"/>'
            o += rose(x - 4, y - 16, 1.1, "#fff", "#d9a0aa") + rose(x + 4, y - 17, 1.1, "#f6c8d0", "#d9a0aa") + rose(x, y - 21, 1, "#f2e2c8", "#d8c0a0")
            o += f'<ellipse cx="{x - 8}" cy="{y - 14}" rx="4" ry="2" fill="#5a8a4a" transform="rotate(-30 {x - 8} {y - 14})"/><ellipse cx="{x + 8}" cy="{y - 14}" rx="4" ry="2" fill="#5a8a4a" transform="rotate(30 {x + 8} {y - 14})"/>'
    # a small table with the cake and champagne at the side
    tx = 466
    cloth = "#fbf8f2" if not dark else "#d8d0c4"
    o += f'<path d="M{tx - 26} 348h52l4 20h-60z" fill="{cloth}"/><path d="M{tx - 26} 348h52" stroke="#e8dccc" stroke-width="1"/>'
    o += f'<rect x="{tx - 12}" y="336" width="24" height="12" fill="#fbf6ee"/><rect x="{tx - 9}" y="326" width="18" height="10" fill="#fbf6ee"/><rect x="{tx - 6}" y="318" width="12" height="8" fill="#fbf6ee"/>'
    o += f'<path d="M{tx - 12} 336h24M{tx - 9} 326h18M{tx - 6} 318h12" stroke="#e8d8c0" stroke-width="1.2"/>' + rose(tx, 316, .8, "#f2b8c6", "#c88a98") + rose(tx + 7, 334, .6, "#f2b8c6", "#c88a98")
    for gx in (tx + 16, tx + 21, tx - 18):
        o += f'<path d="M{gx} 348v-5l-2-7h4l-2 7" stroke="#e8e4dc" stroke-width=".8" fill="#f6d88a" opacity=".9"/>'
    if not dark:
        for k, (x, y, d) in enumerate([(430, 130, 14), (470, 150, 16)]):
            o += motion(f'<g transform="translate({x + 130} {y - 30})"><animateTransform attributeName="transform" type="translate" values="{x} {y};{x + 260} {y - 60}" dur="{d}s" begin="-{k * 4}s" repeatCount="indefinite"/>'
                  f'<path d="M-8 2q8-6 18-2l4-2-2 3q-6 6-20 1z" fill="#fff"/><path d="M0 0q-8-10-16-8q6 2 10 8z" fill="#f4f4f4">'
                  '<animateTransform attributeName="transform" type="scale" values="1 1;1 -.5;1 1" dur=".7s" repeatCount="indefinite"/></path></g>')
    petal = '<ellipse rx="2.4" ry="1.5" fill="#f6c8d0"/>'
    o += "".join(falling(petal, r.uniform(380, 720), r.uniform(-60, 0), r.uniform(10, 16), r.uniform(0, 14)) for _ in range(16))
    return svg(o, defs)


SCENES = {
    "lunar-new-year": lunar,
    "diwali": diwali,
    "ramadan": ramadan,
    "hanukkah": hanukkah,
    "kings-day": kingsday,
    "pride": pride,
    "wedding": wedding,
}

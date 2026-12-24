"""What haunts Halloween: the manor, the tombstones, the brambles and the dead wood, drawn like the houses
(houses.py) and placed with `art()`; the ghosts, the bats and the carved pumpkins, which scenery.py animates.
"""
from __future__ import annotations

import math
from functools import partial

from houses import DRAWINGS, Rng, n, oval, rect
from props import grad, p

GLOW, CORE = "#ffb44a", "#ffe08a"  # lit windows: by dusk as by night
# the lit windows of the manor, in its own units: x, y, width, height
WINDOWS = ((-160, -262, 44, 70), (-160, -156, 44, 70), (-58, -172, 36, 60), (150, -84, 32, 56), (59, -266, 24, 24))


def arch(x: float, y: float, w: float, h: float) -> str:
    """A tall window or a door with a round head."""
    return f"M{n(x)} {n(y + h)}V{n(y + w / 2)}A{n(w / 2)} {n(w / 2)} 0 0 1 {n(x + w)} {n(y + w / 2)}V{n(y + h)}Z"


def manor(_on: bool) -> str:
    """An abandoned Victorian manor: a tower under a witch's hat, a gable with carved bargeboards, a sagging
    porch, slates and boards missing. 400 wide, 540 high, its foot at y = 0; the light comes from the left."""
    r = Rng(31)
    wall, plank, trim, trim2, roof, slate, void = "#4a3658", "#33233f", "#7d6488", "#5a4566", "#2c2038", "#43324f", "#1a1022"
    rim = "#d08a6a"

    def boards(x, y, w, h):
        return (p(rect(x, y, w, h), wall) + p("".join(f"M{x} {b}h{w}" for b in range(y + 9, y + h, 9)), stroke=plank, w=1.8)
            + p("".join(f"M{n(x + r() * (w - 20))} {y + 9 * int(r() * (h // 9))}h{n(8 + r() * 14)}v8h-{n(7 + r() * 12)}Z" for _ in range(w // 26)), void, extra='opacity=".7"'))

    def slates(outline, x0, x1, y0, y1, cid):
        rows = "".join(f"M{x0 - (k % 2) * 7} {y}" + "q7 9 14 0" * ((x1 - x0) // 14 + 2) for k, y in enumerate(range(y0, y1, 11)))
        gone = "".join(f"M{n(x0 + r() * (x1 - x0))} {n(y0 + r() * (y1 - y0))}q7 9 14 0v-9h-14Z" for _ in range(9))
        return p(outline, roof) + f'<clipPath id="{cid}"><path d="{outline}"/></clipPath>' + p(rows, stroke=slate, w=2.2, extra=f'clip-path="url(#{cid})"') + p(gone, void, extra=f'clip-path="url(#{cid})" opacity=".8"')

    def window(x, y, w, h, lit=True):
        o = p(arch(x - 6, y - 6, w + 12, h + 8), trim) + p(arch(x - 6, y - 6, w + 12, h + 8), stroke=trim2, w=2) + p(arch(x, y, w, h), GLOW if lit else void)
        if lit:  # the lamp inside, torn curtains
            o += (p(arch(x + w * .24, y + h * .26, w * .52, h * .7), CORE, extra='opacity=".75"')
                  + p(f"M{x} {y + h}V{n(y + h * .3)}Q{n(x + w * .3)} {n(y + h * .4)} {n(x + w * .16)} {n(y + h * .66)}L{n(x + w * .24)} {n(y + h * .8)}L{n(x + w * .1)} {n(y + h * .9)}Z"
                      f"M{x + w} {y + h}V{n(y + h * .3)}Q{n(x + w * .74)} {n(y + h * .44)} {n(x + w * .86)} {n(y + h * .6)}L{n(x + w * .78)} {n(y + h * .72)}Z", "#8a3a2a", extra='opacity=".6"'))
        else:
            o += p(f"M{x + 3} {y + h - 6}L{n(x + w * .5)} {n(y + h * .3)}L{n(x + w * .6)} {n(y + h * .7)}Z", "#5a4a70", extra='opacity=".6"')
        return (o + p(f"M{n(x + w / 2)} {y}V{y + h}M{x} {n(y + h * .36)}H{x + w}M{x} {n(y + h * .68)}H{x + w}", stroke=plank, w=3.4) + p(f"M{x - 10} {y + h}h{w + 20}v7h{-w - 20}Z", trim)
                + p(f"M{x - 10} {y + h + 7}h{w + 20}", stroke=void, w=2.4, extra='opacity=".6"') + p(f"M{x - 9} {n(y + w / 2)}A{n(w / 2 + 9)} {n(w / 2 + 9)} 0 0 1 {x + w + 9} {n(y + w / 2)}", stroke=trim, w=4))

    def hung(x, y, h, lean):
        """A louvred shutter hanging by one hinge."""
        return f'<g transform="translate({x} {y}) rotate({lean})">' + p(rect(0, 0, 17, h), "#3a5046") + p("".join(f"M3 {k}h11" for k in range(5, h - 3, 5)), stroke="#1e2c28", w=2) + p(f"M0 0H17V{h}H0Z", stroke="#587266", w=1.6) + "</g>"

    hat = "M-196 -288Q-158 -306 -146 -380L-137 -486L-128 -380Q-116 -306 -78 -288Z"
    main = "M-98 -186L-58 -296H158L206 -186Z"
    gable = "M-6 -186L71 -330L148 -186Z"
    chimney = (p("M160 -262L164 -368H192L194 -238Z", "#5a3a48") + p("".join(f"M{162 + (k % 2) * 4} {-360 + k * 10}h28" for k in range(12)) + "".join(f"M{170 + (k * 7) % 18} {-360 + k * 10}v10" for k in range(12)), stroke="#2e1a28", w=1.6)
               + p("M157 -380h40v14h-40ZM164 -396h8v16h-8ZM182 -390h8v10h-8Z", "#6e4a56") + p("M196 -372l-8 14l6 10l-7 12l8 8Z", void))
    crest = "".join(f"M{x} -296v-14l-4 -6l4 -9l4 9l-4 6M{x} -302q9 -10 18 0" for x in range(-52, 156, 18) if not 40 < x < 100)
    ivy_lines = "M-186 0Q-196 -60 -178 -110T-184 -200Q-190 -240 -176 -270M-180 -100q18 -18 34 -14M-182 -186q22 -10 28 -34M-178 -48q22 -10 44 -6"
    ivy = "".join(f"M{n(x)} {n(y)}l5 -5l5 5l-5 7Z" for x, y in ((-192 + r() * 22 + (r() * 46 if k % 4 == 0 else 0), -8 - r() * 262) for k in range(58)))
    carve = "".join(f"M{n(-6 + 77 * t)} {n(-186 - 144 * t)}q9 4 5 14q-10 0 -5 -14" for t in [k / 9 for k in range(1, 9)]) + "".join(f"M{n(148 - 77 * t)} {n(-186 - 144 * t)}q-9 4 -5 14q10 0 5 -14" for t in [k / 9 for k in range(1, 9)])
    posts = ""
    for x in (2, 46, 100, 140):
        posts += (p(f"M{x - 4} -84h8v84h-8Z", trim) + p(f"M{x - 6} -84h12v6h-12ZM{x - 5} -50h10v5h-10ZM{x - 6} -8h12v8h-12Z", "#94799c") + p(f"M{x + 1} -78v70", stroke=trim2, w=3)
            + p(f"M{x + 4} -80q2 16 18 18M{x - 4} -80q-2 16 -18 18", stroke=trim, w=3)
                  + p(oval(x + 10, -74, 3, 3) + oval(x - 10, -74, 3, 3), stroke=trim, w=1.8))
    rail = "".join(f"M{x} -34v30" for x in (10, 18, 26, 34, 108, 120, 132))
    return (f'<defs>{grad("mnl", [(0, "#e08a5a", .24), (.4, "#1a1022", 0), (1, "#0c0614", .5)], True)}{grad("mnh", [(0, "#ffd0a0", .22), (.45, "#1a1022", 0), (1, "#0c0614", .5)], True)}{grad("mns", [(0, "#ffcf70", .5), (1, "#ffcf70", 0)])}</defs>'
            + chimney
            # the main house and its roof with an iron crest
            + boards(-88, -190, 282, 190) + p(rect(-88, -190, 282, 190), "url(#mnl)") + slates(main, -98, 206, -292, -186, "mnm") + p(crest, stroke="#5a4a66", w=2) + p("M-58 -297H158", stroke=trim2, w=4)
            + p("M-104 -190H212V-178H-104Z", trim) + p("M-104 -178H212", stroke=void, w=4, extra='opacity=".6"') + p("".join(f"M{x} -178v9h6v-9Z" for x in range(-92, 200, 17)), trim2)
            # the front gable, its bargeboards and round window
            + p("M6 -186L71 -308L136 -186Z", wall) + p("".join(f"M{n(71 - (k + 1) * 4.8)} {-300 + k * 9}H{n(71 + (k + 1) * 4.8)}" for k in range(12)), stroke=plank, w=1.8) + p("M71 -330L148 -186H132L71 -302L10 -186H-6Z", trim)
            + p("M71 -330L-6 -186", stroke=rim, w=2.4, extra='opacity=".7"')
            + p(carve, stroke="#94799c", w=2.4) + p("M71 -330v-26M65 -346h12M71 -364l-4 8h8Z", stroke=trim2, w=3) + p(gable, "none", void, 1.6, 'opacity=".4"')
            + p(oval(71, -254, 18, 18), trim) + p(oval(71, -254, 12, 12), GLOW) + p(oval(71, -252, 6, 7), CORE) + p("M59 -254h24M71 -266v24M62.500 -262.500l17 17M79.500 -262.500l-17 17", stroke=plank, w=2.4)
            # first floor: someone at the window, a boarded one, a shutter by one hinge
            + window(*WINDOWS[2]) + p("M-46 -112v-22q-5 -4 -3 -13q2 -8 9 -8t9 8q2 9 -3 13v22Z", void) + window(54, -172, 34, 58) + window(144, -172, 36, 60, False)
            + p("M136 -156l52 -8l1 9l-52 9ZM138 -128l50 6l-1 9l-50 -7ZM140 -146l46 22l-4 8l-46 -22Z", "#6a4e44") + p("M140 -151h.1M184 -158h.1M142 -123h.1M184 -117h.1", stroke="#c8a890", w=2.6) + hung(-82, -166, 58, 0)
            + hung(-15, -160, 58, 13) + hung(92, -164, 56, 0)
            + window(*WINDOWS[3]) + window(-62, -76, 36, 56, False)
            # the porch: door ajar on the lit hall, posts with brackets, a broken rail, rotten steps
            + p(arch(48, -76, 46, 72), trim) + p(arch(53, -71, 36, 67), GLOW) + p(arch(60, -58, 22, 54), CORE, extra='opacity=".7"') + p("M53 -4V-53A18 18 0 0 1 66 -70L70 -64V2Z", "#33202c")
            + p("M57 -46l9 -4v18l-9 3ZM57 -22l9 -3v18l-9 1Z", stroke="#5a3e4a", w=2) + p(oval(67, -30, 2, 2), "#d2a24a")
            + p("M-10 -100Q70 -88 156 -98L166 -80Q70 -72 -22 -82Z", roof) + p("".join(f"M{x} {n(-94 + abs(x - 70) * -.03)}q7 8 14 0" for x in range(-8, 150, 14)), stroke=slate, w=2) + p("M-22 -82Q70 -72 166 -80", stroke=trim, w=5)
            + posts + p(rail, stroke=trim2, w=3) + p("M2 -34H40M100 -33L138 -30", stroke=trim, w=4) + p("M118 -32l12 26", stroke=trim, w=3.4)
            + p("M-14 -6H158V2H-14Z", trim2) + p("M36 2H108V9H32ZM30 9H114V17H26Z", "#6a5474") + p("M36 2H108M30 9H114", stroke="#94799c", w=1.8) + p("M53 2H89L118 60H20Z", "url(#mns)")
            # the tower: tall windows, dead ivy, a crooked hat with a dormer and a weathercock
            + boards(-184, -290, 98, 290) + p(rect(-184, -290, 98, 290), "url(#mnh)") + window(*WINDOWS[0]) + window(*WINDOWS[1]) + hung(-180, -146, 62, 0) + hung(-110, -250, 62, 9)
            + p("M-188 0V-290h8V0ZM-92 0V-290h8V0Z", trim) + p("M-188 0V-290", stroke=rim, w=2.6, extra='opacity=".8"') + p("M-190 -180H-80V-170H-190Z", trim) + p("M-190 -170H-80", stroke=void, w=3, extra='opacity=".5"')
            + p(ivy_lines, stroke="#2a1a1e", w=3.4) + p(ivy, "#5a5a3a") + slates(hat, -196, -78, -470, -290, "mnt") + p("M-196 -288Q-158 -306 -146 -380L-137 -486L-139 -380Q-146 -312 -170 -288Z", rim, extra='opacity=".28"')
            + p("M-202 -290H-72V-278H-202Z", trim) + p("".join(f"M{x} -278q5 10 10 0" for x in range(-200, -74, 11)), stroke="#94799c", w=2.4) + p("M-152 -318V-344L-137 -364L-122 -344V-318Z", trim2) + p(arch(-145, -346, 16, 26), GLOW)
            + p("M-137 -346v26M-145 -332h16", stroke=plank, w=2)
            + p("M-137 -484V-536M-154 -510H-120M-154 -510l5 -4M-154 -510l5 4", stroke="#5a4a66", w=3) + p(oval(-137, -490, 5, 5), trim) + p("M-150 -528q8 -2 12 -8q2 -10 10 -8l5 3l-5 2q2 8 -6 12q-10 4 -16 -1Z", "#1a1022")
            # stone footing, dead grass against it
            + p("M-190 -10H-14V4H-190ZM116 -10H198V4H116Z", "#5a5264") + p("M-160 -10v14M-128 -10v14M-96 -10v14M-60 -10v14M-30 -10v14M140 -10v14M170 -10v14", stroke="#322a3c", w=2)
            + p("".join(f"M{x} 6q{n(-3 + r() * 6)} -10 {n(-8 + r() * 16)} {n(-14 - r() * 14)}" for x in range(-196, 204, 9) if not 24 < x < 116), stroke="#3a2c34", w=2.4))


def tombstone(_on: bool, k: int) -> str:
    """A weathered headstone on its mound, about 84 wide and 120 high: arched, a wheel cross, shouldered with a
    winged skull, or snapped in two."""
    r = Rng(60 + k)
    stone, side, light, cut = "#857d92", "#554e62", "#aaa2b6", "#3a3446"
    mound = p("M-62 6Q-50 -8 -24 -9T30 -10Q54 -6 64 6Z", "#33242e") + p("".join(f"M{n(-58 + r() * 116)} {n(4 - r() * 6)}h.1" for _ in range(16)), stroke="#594450", w=4)
    blades = p("".join(f"M{n(x)} 5q{n(-3 + r() * 6)} -10 {n(-8 + r() * 16)} {n(-14 - r() * 12)}" for x in range(-54, 58, 8)), stroke="#4a3e42", w=2.4)
    speck = p("".join(f"M{n(-26 + r() * 52)} {n(-10 - r() * (36 if k == 3 else 70))}h.1" for _ in range(24)), stroke=side, w=2.6, extra='opacity=".6"')
    moss = p("M-32 -4q4 -16 12 -14t10 8t14 2t12 6v4Z", "#5e6a44") + p("M-28 -6q6 -10 12 -8M2 -6q8 -4 14 0", stroke="#8a9660", w=2.4)
    crack = p("M14 -112l-8 18l9 10l-10 20l6 12", stroke=cut, w=2.6) + p("M6 -94l-10 5M5 -64l9 5", stroke=cut, w=1.8)
    if k == 1:
        shape = "M-9 0L-7 -58H-32V-78H-8L-9 -112H9L8 -78H32V-58H7L9 0Z"
        body = (p(shape, side, side, 5) + p("M-26 -68A26 26 0 0 1 26 -68A26 26 0 0 1 -26 -68ZM-17 -68A17 17 0 0 0 17 -68A17 17 0 0 0 -17 -68Z", side) + '<g transform="translate(-3 -2)">'
            + p("M-24 -68A24 24 0 0 1 24 -68A24 24 0 0 1 -24 -68ZM-18 -68A18 18 0 0 0 18 -68A18 18 0 0 0 -18 -68Z", stone) + p(shape, stone)
                + p("M-9 0L-7 -58M-32 -58V-78H-8L-9 -112H9", stroke=light, w=2.4) + p("M0 -104v14l-4 6l8 6l-8 6l8 6l-8 6l8 6l-4 6v30M-26 -68h14M12 -68h14", stroke=cut, w=2, extra='opacity=".75"')
                + p(oval(0, -68, 5, 5), stroke=cut, w=2.4) + "</g>")
        return mound + body + p("M-12 -2q4 -12 10 -8t12 8Z", "#5e6a44") + blades
    if k == 3:
        low = "M-32 0V-52L-18 -60L-6 -50L8 -64L20 -56L32 -62V0Z"
        slab = "M0 0L10 -34Q34 -50 52 -30L58 -4Z"
        return (mound + p(low, side, side, 5) + '<g transform="translate(-4 -2)">' + p(low, stone) + p("M-32 0V-52L-18 -60L-6 -50L8 -64", stroke=light, w=2.6) + speck + p("M-20 -36H18M-20 -28H12M-20 -20H16", stroke=cut, w=3) + "</g>" + moss
                + '<g transform="translate(30 4) scale(.8)">' + p(slab, side, side, 5) + p(slab, stone) + p("M0 0L10 -34Q34 -50 52 -30", stroke=light, w=2.6) + p("M18 -26q6 -5 12 0t12 0", stroke=cut, w=2.6) + "</g>" + blades)
    shape = "M-34 0V-82A34 34 0 0 1 34 -82V0Z" if k == 0 else "M-36 0V-78Q-36 -86 -28 -88Q-24 -112 0 -114Q24 -112 28 -88Q36 -86 36 -78V0Z"
    carved = (p("M-20 -66V-82M-20 -82q12 0 10 8q-2 5 -10 5M-15 -69l7 5M-1 -66V-82M7 -66V-82M7 -82q12 0 10 8q-2 6 -10 5", stroke=cut, w=3.4) + p("M-22 -50H22M-16 -41H16M-20 -32H20", stroke=cut, w=2.4, extra='opacity=".75"') if k == 0
              else p("M-9 -84q0 -14 9 -14t9 14q0 5 -4 6v6h-10v-6q-4 -1 -4 -6Z", light) + p(oval(-4, -85, 2.6, 3) + oval(4, -85, 2.6, 3) + "M0 -81l-2 3h4Z", cut)
                  + p("M-10 -84q-8 -12 -19 -4q3 9 18 8M10 -84q8 -12 19 -4q-3 9 -18 8M-14 -83q-6 -5 -12 -4M14 -83q6 -5 12 -4", stroke=cut, w=2) + p("M-22 -58H22M-18 -48H18M-22 -38H22M-12 -28H12", stroke=cut, w=2.6, extra='opacity=".75"'))
    return (mound + p(shape, side, side, 5) + '<g transform="translate(-4 -2)">' + p(shape, stone) + p(shape.split("V0Z")[0].replace("M-34 0", "M-32 0").replace("M-36 0", "M-34 0"), stroke=light, w=2.4) + speck + carved + crack
        + "</g>" + moss + blades)


def bramble(_on: bool) -> str:
    """A thorny thicket with dark hollows, where eyes can blink. 260 wide, 100 high."""
    r = Rng(77)
    mass = "M-132 4Q-136 -30 -108 -40Q-104 -74 -66 -72Q-44 -98 -10 -86Q18 -104 46 -80Q84 -84 92 -52Q126 -50 132 4Z"
    canes = thorns = ""
    for x0, x1, h in ((-120, -60, 92), (-90, 10, 118), (-40, 70, 128), (10, -70, 112), (50, 124, 104), (90, 30, 96), (110, 150, 62), (-110, -152, 58)):
        canes += f"M{x0} 4Q{x0} {-h} {n((x0 + x1) / 2)} {-h}T{x1} {n(-h * .42)}"
        thorns += "".join(f"M{n(x0 * (1 - t) ** 2 + 2 * x0 * t * (1 - t) + (x0 + x1) / 2 * t * t)} {n(4 * (1 - t) ** 2 - 2 * h * t * (1 - t) - h * t * t)}l{6 if k % 2 else -6} -4" for k, t in enumerate(j / 7 for j in range(1, 7)))
    tones = {"#2c2230": "", "#403040": "", "#58424c": "", "#7a4438": ""}
    keys = list(tones)
    for _ in range(230):
        a, d = r() * math.pi, r() ** .6
        x, y = math.cos(a) * 128 * d, -math.sin(a) * 88 * d - 2
        t, s = r() * 6.28, 7 + r() * 5
        c, q = math.cos(t) * s, math.sin(t) * s
        key = keys[min(3, int((d * .8 - x / 700 + r() * .5) * 2.4))]
        tones[key] += f"M{n(x)} {n(y)}q{n(c * .5 - q * .4)} {n(q * .5 + c * .4)} {n(c)} {n(q)}q{n(-c * .5 + q * .4)} {n(-q * .5 - c * .4)} {n(-c)} {n(-q)}Z"
    return p(canes, stroke="#2a1c26", w=4) + p(thorns, stroke="#2a1c26", w=2) + p(mass, "#1c131f") + "".join(p(d, c) for c, d in tones.items()) + p("M-104 -20Q-60 -58 0 -50T108 -22Q50 -4 0 -12T-104 -20Z", "#120b16", extra='opacity=".8"')


def dead_wood(spots, seed: int) -> list[tuple[str, float]]:
    """Bare trees at (x, foot, height), as strokes from the trunks to the twigs: [(path, width)]."""
    r = Rng(seed)
    out = ["", "", ""]

    def grow(x, y, a, length, depth):
        x2, y2 = x + math.cos(a) * length, y - math.sin(a) * length
        out[min(depth, 2)] += f"M{n(x)} {n(y)}Q{n((x + x2) / 2 + (r() - .5) * length * .3)} {n((y + y2) / 2)} {n(x2)} {n(y2)}"
        if depth < 4:
            for s in (-1, 1):
                grow(x2, y2, a + s * (.25 + r() * .45), length * (.6 + r() * .18), depth + 1)
    for x, y, h in spots:
        grow(x, y + 3, math.pi / 2 + (r() - .5) * .3, h * .36, 0)
    return list(zip(out, (2.2, 1.2, .6), strict=True))


def bat(up: bool) -> str:
    """A bat with fingered wings, raised or lowered: the same path commands, so that one turns into the other."""
    w = -9 if up else 3
    m = -8 if up else -5
    half = [(-1.2, -7.4), (-2.6, -4.2), (-3.4, -1.6)]
    d = "M0 -4.6"
    for s in (1, -1):
        wing = (f"C{s * -6} {m} {s * -11} {n(m + (w - m) * .4)} {s * -18} {w}Q{s * -13.500} {w + 2.4} {s * -13.800} {w + 7}Q{s * -9.500} {n(w * .6 + 3)} {s * -8.800} {n(w * .5 + 8)}Q{s * -5.400} {n(w * .3 + 4)} {s * -3.200} 5.4"
                if s == 1 else f"Q5.4 {n(w * .3 + 4)} 8.8 {n(w * .5 + 8)}Q9.5 {n(w * .6 + 3)} 13.8 {w + 7}Q13.5 {w + 2.4} 18 {w}C11 {n(m + (w - m) * .4)} 6 {m} 3.4 -1.6")
        d += "".join(f"L{x} {y}" for x, y in half) + wing + "L0 8.4L3.2 5.4" if s == 1 else wing + "L2.6 -4.2L1.2 -7.4"
    return d + "Z"


def ghost(eye: str) -> str:
    """A ghost in a torn shroud, arms raised, fading away towards its feet; `ghost_defs()` holds its gradient."""
    shroud = ("M0 -22C8 -22 12 -16 12 -9C13 -5 17 -6 21 -12C23 -15 26 -13 25 -9C23 -1 19 5 13 8C13 17 17 25 26 32C19 32 16 29 12 31C9 34 9 38 4 42C4 36 1 34 -2 35C-6 36 -7 40 -12 40"
              "C-9 34 -11 31 -15 30C-12 23 -12 15 -12 8C-17 6 -21 2 -23 -4C-25 -8 -22 -11 -19 -9C-16 -6 -13 -5 -12 -9C-12 -16 -8 -22 0 -22Z")
    return (f'<path d="{shroud}" fill="url(#ghf)"/><path d="M-8 -14C-11 0 -9 14 -12 28M-4 14C-5 22 -4 28 -6 35'
            'M3 13C3 22 6 28 6 36M9 6C9 16 12 24 18 30M-12 -2C-15 0 -18 -2 -20 -5M12 -2C16 -1 19 -4 22 -8" stroke="{eye}" stroke-width="1.1" stroke-linecap="round" fill="none" opacity=".28"/>'
            '<path d="M-9 -12Q-7 -19 0 -20" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" fill="none" opacity=".8"/>'
            f'<path d="M-8.600 -10.500Q-5 -13.500 -2 -8.600Q-3 -3 -6 -4Q-9 -6 -8.600 -10.500ZM8.600 -10.500Q5 -13.500 2 -8.600Q3 -3 6 -4Q9 -6 8.600 -10.500ZM0 1Q4 2 3.600 8Q2.600 13 0 13T-3.600 8Q-4 2 0 1Z" fill="{eye}"/>'
            f'<path d="M-10 -13.500Q-6 -17 -2.500 -13M10 -13.500Q6 -17 2.500 -13" stroke="{eye}" stroke-width=".9" fill="none" opacity=".5"/>')


def ghost_defs(tone: str) -> str:
    return grad("ghf", [(0, tone, 1), (.55, tone, .92), (1, tone, .05)])


CARVED = (  # three faces: eyes, nose and mouth, in the units of a pumpkin 48 wide
    "M-13 -7L-3 -3L-8 2ZM13 -7L3 -3L8 2ZM0 -1L-2.500 4H2.500ZM-15 4L-10 6L-8 3.500L-5 7L-2 5L0 8L2 5L5 7L8 3.500L10 6L15 4Q12 13 7 14L5 11L2 15L-1 12L-4 15L-7 12Q-13 11 -15 4Z",
    "M-13 -4Q-9 -11 -4 -4Q-8 -1 -13 -4ZM13 -4Q9 -11 4 -4Q8 -1 13 -4ZM-1.500 0L-3 4L-.5 3.500ZM1.500 0L3 4L.5 3.500ZM-14 5Q0 12 14 5Q13 12 8 14V10.500H4V15Q0 16 -4 15V11H-8V14Q-13 12 -14 5Z",
    "M-14 -9L-4 -5Q-4 1 -9 0Q-13 -2 -14 -9ZM14 -9L4 -5Q4 1 9 0Q13 -2 14 -9ZM0 0L-3 3L0 5L3 3ZM-13 8L-9 5L-6 9L-3 5L0 9L3 5L6 9L9 5L13 8L9 14L6 10L3 15L0 11L-3 15L-6 10L-9 14Z",
)


def pumpkin(face: str) -> str:
    """A ribbed pumpkin carved right through its flesh and lit by a candle, 48 wide, resting at y = 16; `pumpkin_defs()` holds its gradients."""
    ribs = "".join(p(oval(x, 1 + abs(x) * .06, w, 15.4 - abs(x) * .17), c)
        + p(oval(x, 1 + abs(x) * .06, w, 15.4 - abs(x) * .17), "url(#pks)") for x, w, c in ((-17, 8, "#a8460f"), (17, 8, "#983c0c"), (-10, 9, "#cc5e16"), (10, 9, "#ba5212"), (0, 9.500, "#e07420")))
    return ('<ellipse cx="2" cy="16" rx="27" ry="3.2" fill="#000" opacity=".3"/>' + ribs + p("M-21 -7Q-18 -13 -13 -13M-11 -11Q-8 -14.500 -5 -14.500", stroke="#ffc890", w=1.4, extra='opacity=".6"')
            + p("M-13.500 -13Q-14.500 0 -13 14M13.500 -13Q14.500 0 13 14M-5 -14Q-6.500 0 -5 16M5 -14Q6.500 0 5 16", stroke="#7a2e08", w=.9, extra='opacity=".55"')
            + p("M-5 -13Q0 -10.500 5 -13L3 -17Q2.500 -22 8 -25L4.500 -27.500Q-2 -24 -2 -17Z", "#5c6a2c") + p("M-2.500 -13Q-.5 -20 4 -26M1.500 -13Q.8 -20 6 -25.500", stroke="#93a04c", w=.9)
            + p("M4 -14q8 -5 12 0t8 -2q2 -3 -1 -4", stroke="#5c6a2c", w=1.2)
            + p(face, "#7a2c06", "#7a2c06", 2.2) + p(face, "url(#pkl)") + p(face, stroke="#ffd98a", w=.5, extra='opacity=".8"'))


def pumpkin_defs() -> str:
    return (grad("pks", [(0, "#ffd9a0", .3), (.4, "#7a2e08", 0), (1, "#4a1604", .55)])
        + '<radialGradient id="pkl" cx=".5" cy=".75" r=".7"><stop offset="0" stop-color="#fff3b8"/><stop offset=".45" stop-color="#ffc93e"/><stop offset="1" stop-color="#f08418"/></radialGradient>')


DRAWINGS.update({"manor": manor, "bramble": bramble, **{f"tomb-{k}": partial(tombstone, k=k) for k in range(4)}})

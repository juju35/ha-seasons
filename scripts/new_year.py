"""New Year: a family toasts on the snowy shore of a mountain lake, under the fireworks."""
from __future__ import annotations

import math
import random

import holidays as HO
import people as PE
import scenery as S
from houses import art
from scenery import X0, W, _n, big, f, falling, lin, motion, stars, twinkle
from scenery import _blend as mix


def fractal(r, a, b, rough, depth):
    """A jagged line from a to b (midpoint displacement)."""
    if depth == 0:
        return [a]
    m = ((a[0] + b[0]) / 2 + r.uniform(-.06, .06) * (b[0] - a[0]), (a[1] + b[1]) / 2 + r.uniform(-1, 1) * rough)
    return fractal(r, a, m, rough * .52, depth - 1) + fractal(r, m, b, rough * .52, depth - 1)


def P(pts):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)


def alp(x, y, wl, wr, base, seed, lit, shade, rock, rock2):
    """One snowy peak lit from the left: a jagged outline, its shaded face behind a broken ridge,
    couloirs and bands of bare rock."""
    r = random.Random(seed)
    L = fractal(r, (x - wl, base), (x, y), (base - y) * .13, 5)
    R = fractal(r, (x, y), (x + wr, base), (base - y) * .13, 5) + [(x + wr, base)]
    ridge = [(x + math.sin(k * 1.9 + seed) * (4 + k * 1.6) + k * wr * .012, y + (base - y) * k / 11) for k in range(12)]
    o = f'<path d="{P(L + R)}Z" fill="{lit}"/><path d="{P([(x, y)] + R[1:] + ridge[:0:-1])}Z" fill="{shade}"/>'
    spurs, rk, rk2 = [], [], []
    H = base - y
    for k in range(9):  # shaded side of the spurs running down the sunlit face
        t = .16 + k * .09
        sx = x - wl * t * r.uniform(.25, .8)
        sy = y + H * t * r.uniform(.95, 1.15)
        ln = H * r.uniform(.14, .3)
        spurs.append(f"M{f(sx)} {f(sy)}l{f(ln * .12)} {f(ln * .45)}l{f(-ln * .1)} {f(ln * .25)}l{f(ln * .16)} {f(ln * .4)}l{f(ln * .3)} {f(-ln * .1)}l{f(-ln * .12)} {f(-ln * .4)}z")
    for side, out in ((-1, rk), (1, rk2)):
        for _ in range(46):
            t = r.uniform(.1, .95)
            half = (wl if side < 0 else wr) * t
            px, py = x + side * r.uniform(.06, .86) * half, y + H * t + r.uniform(0, 5)
            if py > base - 4:
                continue
            h = r.uniform(5, 15) * (.6 + t * .7)
            sl = side * (wl if side < 0 else wr) / H * .55  # lean of the slope
            w = r.uniform(1.6, 4)
            out.append(f"M{f(px)} {f(py)}l{f(w + sl * h * .3)} {f(h * .3)}l{f(-w * .3 + sl * h * .3)} {f(h * .3)}l{f(w * .5 + sl * h * .4)} {f(h * .4)}l{f(-w * 1.1 - sl * h * .45)} {f(-h * .35)}l{f(-w * .7 - sl * h * .2)} {f(-h * .25)}z")
    return o + f'<path d="{"".join(spurs)}" fill="{shade}" opacity=".75"/><path d="{"".join(rk)}" fill="{rock}"/><path d="{"".join(rk2)}" fill="{rock2}"/>'


def firs(r, x0, x1, yf, hmin, hmax, body, snow, step):
    """A row of snow-laden firs as two paths: the bodies and the snow on their boughs."""
    b, s = [], []
    x = x0
    while x < x1:
        h, y = r.uniform(hmin, hmax), yf(x)
        w = h * r.uniform(.2, .26)
        n = 4 if h < 26 else 5
        pl, pr, sn = [], [], []
        for i in range(1, n + 1):
            t = i / n
            yy, ww = y - h * (1 - t) * .97 - h * .03, w * t
            pl.append((x - ww, yy))
            pl.append((x - ww * .55, yy - h * .03))
            pr.append((x + ww, yy))
            pr.append((x + ww * .55, yy - h * .03))
            sn.append(f"M{f(x - ww * .9)} {f(yy - h * .015)}Q{f(x - ww * .4)} {f(yy - h * .1)} {f(x + ww * .1)} {f(yy - h * .15)}Q{f(x + ww * .3)} {f(yy - h * .07)} {f(x + ww * .55)} {f(yy - h * .04)}Q{f(x)} {f(yy - h * .045)} "
                f"{f(x - ww * .9)} {f(yy - h * .015)}Z")
        b.append(f"M{f(x)} {f(y - h)}" + "".join(f"L{f(a)} {f(c)}" for a, c in pr) + "".join(f"L{f(a)} {f(c)}" for a, c in reversed(pl)) + "Z")
        s += sn
        x += r.uniform(*step)
    return f'<path d="{"".join(b)}" fill="{body}"/><path d="{"".join(s)}" fill="{snow}"/>'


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


def new_year(dark: bool) -> str:
    def N(c):
        return HO.nightc(c, dark)

    if dark:
        cols = ["#ffd34d", "#ff5a8a", "#6fc3ff", "#8df08a", "#c99bff"]
        lit, shade, rock, rock2 = "#7583b4", "#3d4780", "#2c3365", "#252b58"
        flit, fshade = "#3a4378", "#2a315f"
        wood, wsnow, w2, w2snow = "#1c2350", "#5a689c", "#121738", "#8492be"
        wt, wb, shore, shore2, edge = "#26306a", "#090b26", "#a3b1d4", "#7483b0", "#c3cfe8"
        st, st2, st3, lamp, iron = "#5a6088", "#41466c", "#2c3054", "#ffe08a", "#11132c"
        gold = "#ffcf70"
    else:
        cols = ["#f0a51e", "#e23a72", "#2f86e4", "#35a552", "#8450d2"]
        lit, shade, rock, rock2 = "#f6eef4", "#b3a3cb", "#9384b0", "#8676a6"
        flit, fshade = "#dcc2d6", "#c0a4c8"
        wood, wsnow, w2, w2snow = "#8778a8", "#e2d8e8", "#54527e", "#f1eaf4"
        wt, wb, shore, shore2, edge = "#c6a6c8", "#5b5594", "#efe9f4", "#cfc3e0", "#ffffff"
        st, st2, st3, lamp, iron = "#cdc4d2", "#a89db4", "#83789a", "#fff0b8", "#38344e"
        gold = "#ffd98a"
    k = "d" if dark else "l"
    defs = [lin("lk" + k, [(0, big(wt)), (1, big(wb))]), lin("sh" + k, [(0, edge), (.25, shore), (1, shore2)]),
            f'<linearGradient id="mist{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{lit}" stop-opacity="0"/><stop offset="1" stop-color="{lit}" stop-opacity="{.3 if dark else .6}"/></linearGradient>']
    p = []
    if dark:
        p.append(stars(90, 121, "#ffffff", 230))
    # smoke of the earlier shells: long thin veils, not discs
    sm = "#5a5688" if dark else "#fff2ea"
    p.append(f'<g fill="{sm}" opacity="{.16 if dark else .4}"><path d="M430 150Q500 128 560 142T700 134Q650 156 580 156T430 150Z"/><path d="M500 214Q560 200 620 208T720 204Q680 224 610 222T500 214Z"/>'
        f'<path d="M-300 168Q-200 146 -120 158T40 150Q-20 176 -110 174T-300 168Z"/><path d="M60 118Q150 100 220 110T330 104Q280 124 210 124T60 118Z"/></g>')
    r = random.Random(41)
    shells = [(584, 108, 62, 34, "chrys", 0, 4, 0), (500, 196, 40, 24, "peony", 1, 0, 1.1), (678, 190, 48, 26, "willow", 0, 0, 2.2), (512, 74, 31, 20, "peony", 3, 0, 1.7),
              (672, 74, 37, 24, "peony", 4, 1, .5), (-120, 130, 46, 26, "willow", 0, 0, 2.6), (160, 92, 38, 24, "chrys", 2, 1, 1.4), (-290, 100, 32, 20, "peony", 1, 0, 3.1)]
    # mountains: a pale far range, then the massif
    for i, (x, y, a, b) in enumerate([(-320, 246, 90, 100), (-170, 232, 110, 100), (-20, 250, 100, 110), (110, 234, 100, 100), (250, 246, 90, 110), (400, 230, 110, 110), (540, 246, 100, 90), (690, 234, 100, 90)]):
        p.append(alp(x, y, a, b, 326, 60 + i, flit, fshade, fshade, mix(fshade, shade, .3)))
    for i, (x, y, a, b) in enumerate([(-250, 218, 130, 140), (-60, 240, 110, 110), (60, 206, 140, 130), (330, 232, 120, 120), (200, 244, 90, 100), (650, 226, 130, 120), (468, 238, 100, 90), (560, 196, 150, 150)]):
        p.append(alp(x, y, a, b, 336, 80 + i, lit, shade, rock, rock2))
    p.append(f'<rect x="{X0}" y="276" width="{W - X0}" height="62" fill="url(#mist{k})"/>')
    # two rows of snowy firs down to the shore
    r2 = random.Random(5)
    p.append(firs(r2, X0 - 6, 726, lambda x: 332 + math.sin(x / 47) * 4, 18, 32, wood, wsnow, (7, 12)))
    p.append(firs(r2, X0 - 6, 726, lambda x: 343 + math.sin(x / 31) * 2, 22, 42, w2, w2snow, (10, 17)))
    # ── the lake, mirroring peaks, wood and fireworks
    p.append(f'<rect x="{X0}" y="344" width="{W - X0}" height="136" fill="url(#lk{k})"/>')
    r3 = random.Random(9)
    refl = [(-250, 60, 78), (60, 66, 84), (330, 44, 70), (560, 76, 92), (468, 40, 50), (-60, 40, 60), (650, 48, 70)]
    p.append(f'<path d="{"".join(f"M{x - w} 344L{x - w * .4:.0f} {344 + h * .5:.0f}l4 -3L{x} {344 + h}l5 -6L{x + w * .5:.0f} {344 + h * .42:.0f}l-3 -4L{x + w} 344Z" for x, h, w in refl)}" fill="{lit}" opacity="{.09 if dark else .17}"/>')
    tr = []
    x = X0
    while x < 726:
        h, w = r3.uniform(14, 34), r3.uniform(4, 8)
        tr.append(f"M{f(x - w)} 345L{f(x - w * .5)} {f(345 + h * .55)}l1.5 -1L{f(x)} {f(345 + h)}l1 -2L{f(x + w * .6)} {f(345 + h * .5)}L{f(x + w)} 345Z")
        x += r3.uniform(7, 12)
    p.append(f'<path d="{"".join(tr)}" fill="{w2}" opacity=".45"/>')
    # broken columns of coloured light under each burst, wider and looser towards us
    for (fx, _fy, rr, _n1, kind, ci, _c2, _d) in shells:
        c = gold if kind == "willow" else cols[ci]
        d = []
        for j in range(34):
            t = j / 34
            yy = 350 + t * 92
            w = r3.uniform(3, 9) * (1 + t * 1.6)
            d.append(f"M{f(fx + r3.gauss(0, rr * (.14 + t * .3)) - w / 2)} {f(yy)}q{f(w / 2)} {f(.6 + t)} {f(w)} 0")
        p.append(f'<path d="{"".join(d)}" stroke="{mix(c, "#ffffff", .15)}" stroke-width="1.5" stroke-linecap="round" fill="none" opacity="{.75 if dark else .7}"/>')
    # ripples
    rp = "".join(f"M{f(x)} {f(y)}q{f(w / 4)} -1.2 {f(w / 2)} 0t{f(w / 2)} 0" for x, y, w in ((r3.uniform(X0, W), 350 + 88 * r3.random() ** 1.3, r3.uniform(12, 40)) for _ in range(90)))
    p.append(f'<path d="{rp}" stroke="{edge}" stroke-width=".9" fill="none" opacity="{.22 if dark else .42}" stroke-linecap="round"/>')
    # far shore: a clean bank of snow
    p.append(f'<path d="M{X0} 341Q-200 338 -60 342T240 341T500 342T720 340V346Q560 349 420 346T140 347T-160 346T{X0} 347Z" fill="{edge if not dark else w2snow}"/>')
    glx = random.Random(127)
    p.append(motion("".join(f'<path d="M{_n(x)} {_n(y)}h{_n(glx.uniform(6, 16))}" stroke="{glx.choice(cols + [gold, gold])}" stroke-width="1.4" stroke-linecap="round" opacity="0.8">{twinkle(glx.uniform(1.5, 3), glx.uniform(0, 3), .1)}</path>'
                            for x, y in [(glx.uniform(X0, 400), glx.uniform(374, 424)) for _ in range(26)])))
    # ── the stone bridge: courses of ashlar, voussoirs, cutwaters, snow on the parapet, lamps, garlands
    dk = lambda x: 312 + ((x + 60) / 320) ** 2 * 12  # noqa: E731
    top = [(x, dk(x)) for x in range(-364, 262, 16)]
    A = range(-350, 240, 100)
    holes = "".join(f"M{a} 362V350a36 27 0 0 1 72 0V362Z" for a in A)
    p.append(f'<path d="{"".join(f"M{a} 362V352a36 27 0 0 1 72 0V362Z" for a in A)}" fill="{st3}" opacity=".5"/>')
    p.append(f'<path fill-rule="evenodd" d="{P(top)}L262 362H-364Z{holes}" fill="{st2}"/>')
    r4 = random.Random(12)
    blk = {st: [], mix(st2, st3, .35): [], mix(st, st2, .5): []}
    for a in list(A) + [250]:
        for row in range(8):
            y0 = 322 + row * 5
            for q in range(6):
                bx = a - 28 + q * 12 + (row % 2) * 6
                cx, cy = bx + 5, y0 + 2
                inside = any((cx - (h + 36)) ** 2 / 43 ** 2 + (cy - 350) ** 2 / 34 ** 2 < 1 or (h - 4 < cx < h + 76 and cy > 348) for h in A)
                if inside or bx > 246 or y0 < dk(bx) + 7:
                    continue
                r4.choice(list(blk.values())).append(f"M{bx} {y0}h11v4h-11z")
    p += [f'<path d="{"".join(d)}" fill="{c}" opacity=".8"/>' for c, d in blk.items()]
    vs = "".join(f"M{f(a + 36 + math.cos(t) * 36)} {f(350 - math.sin(t) * 27)}L{f(a + 36 + math.cos(t) * 42)} {f(350 - math.sin(t) * 33)}" for a in A for t in [j * math.pi / 13 for j in range(14)])
    p.append(f'<path d="{"".join(f"M{a - 3} 351a39 30 0 0 1 78 0" for a in A)}" stroke="{st}" stroke-width="6" fill="none"/><path d="{vs}" stroke="{st3}" stroke-width=".9"/>'
        f'<path d="{"".join(f"M{a + 33} 324l3 -4h0l3 4l-1 6h-4z" for a in A)}" fill="{edge}" opacity=".5"/>')
    p.append("".join(f'<path d="M{a - 26} 364V340l12 -5l12 5v24z" fill="{st}"/><path d="M{a - 14} 335l12 5v24h-12z" fill="{st3}" opacity=".45"/><path d="M{a - 28} 341q6 -8 14 -8t14 8q-14 -4 -28 0z" fill="{edge}"/>' for a in A))
    para = [(x, y + 6) for x, y in top]
    p.append(f'<path d="{P(top)}L262 {f(dk(262) + 7)}L{"L".join(f"{f(x)} {f(y + 2)}" for x, y in reversed(para))}Z" fill="{st}"/><path d="{P([(x, y + 8) for x, y in top])}" stroke="{st3}" stroke-width="1.2" fill="none" opacity=".7"/>'
             f'<path d="{P([(x, y - 1 - (i * 7 % 3) * .5) for i, (x, y) in enumerate(top)])}" stroke="{edge}" stroke-width="4.5" stroke-linecap="round" fill="none"/>')
    lamps = [-314, -214, -114, -14, 86, 186]
    for a, b in zip(lamps, lamps[1:], strict=False):
        ya, yb = dk(a) - 25, dk(b) - 25
        p.append(f'<path d="M{a} {f(ya)}Q{(a + b) / 2} {f((ya + yb) / 2 + 26)} {b} {f(yb)}" stroke="{iron}" stroke-width=".8" fill="none"/><path d="'
                 + "".join(f"M{f(a + (b - a) * t)} {f(ya * (1 - t) ** 2 + 2 * ((ya + yb) / 2 + 26) * t * (1 - t) + yb * t * t + 1.5)}h.1" for t in [j / 11 for j in range(1, 11)])
                 + f'" stroke="{lamp if dark else "#ffc94a"}" stroke-width="2.6" stroke-linecap="round"/>')
    for x in lamps:
        y = dk(x) - 2
        p.append(f'<path d="M{x - 3} {f(y)}h6l-1.5 -4h-3zM{x - .9} {f(y - 3)}v-24h1.800v24zM{x - 3} {f(y - 18)}h6" fill="{iron}" stroke="{iron}" stroke-width=".8"/>'
            f'<path d="M{x - 3.6} {f(y - 36)}h7.200l-1.4 9h-4.400z" fill="{lamp}" stroke="{iron}" stroke-width=".9"/><path d="M{x} {f(y - 36)}v9" stroke="{iron}" stroke-width=".6"/>'
                f'<path d="M{x - 5} {f(y - 36)}q5 -7 10 0z" fill="{iron}"/><path d="M{x - 4.5} {f(y - 37.5)}q4.5 -6 9 0q-4.5 -2 -9 0z" fill="{edge}"/>'
                 f'<path d="{"".join(f"M{f(x - 2 - j * .5 + (j * 7 % 3))} {368 + j * 6}h{f(4 + j)}" for j in range(8))}" stroke="{lamp}" stroke-width="1.5" opacity="{.7 if dark else .55}" stroke-linecap="round"/>')
    # ── the headland where it lands: rocks, firs hung with lights
    p.append(f'<path d="M210 366Q214 340 246 326Q292 312 330 324Q376 336 398 352Q408 362 384 366Q300 376 210 366Z" fill="url(#sh{k})"/><path d="M212 366Q250 356 300 362T398 354Q408 362 384 367Q300 377 212 366Z" fill="{shore2}"/>'
             f'<g fill="{st3}"><path d="M206 370l6 -9l11 -3l8 6l2 6z"/><path d="M356 370l5 -8l13 -2l10 6l1 4z"/><path d="M392 366l5 -7l9 1l5 6z"/><path d="M276 374l6 -6l10 0l6 6z"/></g>'
             f'<path d="M211 361l12 -3l7 5q-10 -3 -19 -2zM361 362l13 -2l9 5q-12 -4 -22 -3zM397 359l9 1l4 4q-7 -3 -13 -4z" fill="{edge}"/>')
    def lit_fir(x, y, s):
        r5 = random.Random(x)
        o = art("fir", x, y, s, dark)
        for j in range(20):
            t = r5.uniform(.08, .95)
            o += f'<circle cx="{f(x + r5.uniform(-.85, .85) * 29 * s * t)}" cy="{f(y - 14 * s - 112 * s * (1 - t))}" r="{f(1 + s * .5)}" fill="{["#ffe08a", "#ff8a7a", "#8fd0ff", "#ffcf70"][j % 4]}"/>'
        return o
    p.append(art("fir", 262, 346, .46, dark) + lit_fir(296, 352, .62) + art("fir", 330, 350, .5, dark) + art("fir", 356, 354, .36, dark))
    # a rowing boat moored for the winter, snow on its thwarts
    p.append(f'<path d="M96 408Q130 416 176 404L172 411Q136 424 104 417Z" fill="#000" opacity=".2"/><path d="M92 396Q134 408 182 390Q178 408 162 412Q124 420 106 412Q96 406 92 396Z" fill="{N("#a5563a")}"/>'
        f'<path d="M94 401Q134 413 180 396" stroke="{N("#f1e6d2")}" stroke-width="2.2" fill="none"/><path d="M92 396Q134 408 182 390Q136 396 92 396Z" fill="{N("#5a3020")}"/>'
             f'<path d="M108 397q8 -4 16 1l-2 3zM140 398q8 -5 16 -2l-1 3z" fill="{edge}"/><path d="M118 400L88 388M118 400l-34 -9l-4 -4l7 0z" stroke="{N("#c39a68")}" stroke-width="1.8" fill="{N("#c39a68")}"/>'
                 f'<path d="M106 418q22 6 50 0M112 423h30" stroke="{edge}" stroke-width="1" opacity=".45" fill="none"/>')
    # ice at the edge of the near shore
    p.append(f'<g fill="{mix(shore, wt, .35)}" stroke="{edge}" stroke-width=".8"><path d="M-330 432l40 -8l52 4l30 -6l24 8l-40 8h-90z"/><path d="M-150 430l28 -7l46 5l-20 9h-44z"/><path d="M10 436l34 -9l40 3l26 -5l30 8l-36 8h-80z"/>'
        f'<path d="M196 432l24 -6l44 4l-14 8h-46z"/><path d="M318 430l30 -8l40 4l-18 9h-44z"/></g>')
    # ── the near shore: drifts, blue hollows, footprints from the left to the party
    p.append(f'<path d="M{X0} 446Q-280 434 -190 442T0 440T190 442T360 430T540 424T720 420V480H{X0}Z" fill="url(#sh{k})"/><path d="M{X0} 446Q-280 434 -190 442T0 440T190 442T360 430T540 424T720 420" stroke="{edge}" stroke-width="2.6" fill="none"/>'
             f'<path d="M{X0} 462Q-240 450 -110 460T140 458Q60 470 -80 468T{X0} 462ZM180 466Q300 448 420 456T640 450Q560 464 440 466T180 466ZM-60 476Q60 466 200 474T420 472Q300 482 120 480Z" fill="{shore2}" opacity=".7"/>')
    fp = "".join(f"M{f(150 + j * 15)} {f(472 - j * .9 + (j % 2) * 5)}a3.4 1.7 -14 1 0 6.5 -1.200a3.4 1.7 -14 1 0 -6.5 1.2" for j in range(20))
    p.append(f'<path d="{fp}" fill="{mix(shore2, shade, .5)}" opacity=".8"/>')
    r6 = random.Random(77)
    p.append(f'<path d="{"".join(f"M{f(r6.uniform(X0, W))} {f(r6.uniform(446, 478))}h.1" for _ in range(110))}" stroke="{edge}" stroke-width="1.5" stroke-linecap="round" opacity=".9"/>')
    # rockets planted in the snow, one bench with a blanket
    p.append(f'<g transform="translate(214 456)"><path d="M-20 6q22 -9 48 0z" fill="{edge}"/>' + "".join(
        f'<path d="M{x} 4L{x + t} -38" stroke="{N("#c39a68")}" stroke-width="1.4"/><path d="M{x + t * .5 - 3} -24L{x + t - 3} -44h6L{x + t * .5 + 3} -24z" fill="{N(c)}"/>'
            f'<path d="M{x + t - 4.5} -43l{t * .1 + 4.5} -10l{4.5 - t * .1} 10z" fill="{N("#f2c84a")}"/><path d="M{x + t * .62 - 3} -30h6M{x + t * .8 - 3} -37h6" stroke="{N("#ffffff")}" stroke-width="1.4"/>'
        for x, t, c in [(-10, -5, "#d23b4a"), (2, 1, "#2f7fc0"), (14, 6, "#3a9a5a")]) + "</g>")
    p.append(f'<g transform="translate(300 460)"><ellipse cx="0" cy="3" rx="42" ry="4" fill="{shore2}"/><path d="M-32 2V-26M32 2V-26M-24 2v-12M24 2v-12" stroke="{iron}" stroke-width="2.6"/>'
        f'<path d="M-38 -14h76v4h-76zM-36 -27h72v4h-72zM-36 -20h72v3.500h-72z" fill="{N("#9a6238")}"/><path d="M-39 -15q10 -4 24 -2.500t24 -.5t30 2q-20 3 -39 1.500t-39 -.5zM-37 -28q16 -4 36 -2t38 1q-20 3 -38 1t-36 0z" fill="{edge}"/>'
             f'<path d="M4 -29h22l3 19h-24z" fill="{N("#b83a4a")}"/><path d="M9 -29l1 19M15 -29l1.5 19M21 -29l2 19M4.5 -23h22.500M5 -17h23" stroke="{N("#f1dfb8")}" stroke-width="1.2" opacity=".8"/>'
                 f'<path d="M5 -10v3M9 -10v3M13 -10v3M17 -10v3M21 -10v3M25 -10v3M28 -10v3" stroke="{N("#b83a4a")}" stroke-width="1"/></g>')
    # ── the party: firs behind, posts carrying a string of bulbs
    p.append(art("fir", 708, 446, 1.35, dark) + lit_fir(668, 440, .92) + art("fir", 446, 444, .82, dark))
    wd, wd2 = N("#7a5236"), N("#a9774e")
    q = lambda t, a=(464, 300), c=(576, 346), b=(692, 296): (a[0] * (1 - t) ** 2 + 2 * c[0] * t * (1 - t) + b[0] * t * t, a[1] * (1 - t) ** 2 + 2 * c[1] * t * (1 - t) + b[1] * t * t)  # noqa: E731
    for x, y in ((464, 296), (692, 292)):
        p.append(f'<path d="M{x - 2.6} 450V{y}h5.200V450z" fill="{wd}"/><path d="M{x - 1.5} 448V{y}" stroke="{wd2}" stroke-width="1.2"/><path d="M{x - 4} {y}q4 -7 8 0z" fill="{edge}"/><path d="M{x - 12} 452q12 -12 24 0z" fill="{edge}"/>'
                 f'<path d="M{x} {y + 34}h{12 if x < 500 else -12}v4" stroke="{iron}" stroke-width="1.6" fill="none"/>')
        lx = x + (12 if x < 500 else -12)
        p.append(f'<path d="M{lx - 4} {y + 41}h8l1.5 13h-11z" fill="{lamp if dark else "#ffe7a0"}" stroke="{iron}" stroke-width="1.2"/><path d="M{lx - 5.5} {y + 41}l5.5 -5l5.5 5z" fill="{iron}"/>'
            f'<path d="M{lx} {y + 41}v13" stroke="{iron}" stroke-width=".7"/><path d="M{lx - 1.3} {y + 53}q-1 -4 1.3 -7q2.3 3 1.3 7z" fill="#ff9a3c"/>')
    p.append(f'<path d="M464 300Q576 346 692 296" stroke="{iron}" stroke-width="1.3" fill="none"/>')
    for j in range(13):
        bx, by = q(.05 + j * .075)
        c = ["#ffd24a", "#ff7a6a", "#7cc4ff", "#9fe07a"][j % 4]
        p.append(f'<path d="M{f(bx - 1.3)} {f(by)}h2.600v3h-2.600z" fill="{iron}"/><path d="M{f(bx - 1.2)} {f(by + 3)}q-2.6 2.5 -1.6 5.200q2.8 3.4 5.6 0q1 -2.7 -1.6 -5.200z" fill="{c}"/>'
            f'<path d="M{f(bx - 1.4)} {f(by + 5)}q-.8 1.6 .2 3" stroke="#fff" stroke-width=".8" fill="none" opacity=".85"/>')
    # fire bowl, its flames in three nested tongues
    p.append(f'<g transform="translate(404 462)"><ellipse cx="0" cy="2" rx="26" ry="4" fill="{mix(shore2, shade, .4)}"/><path d="M-12 -10L-17 2M12 -10L17 2M0 -8V3" stroke="{iron}" stroke-width="2.4"/>'
        f'<path d="M-20 -20H20Q17 -5 0 -5T-20 -20Z" fill="{mix(iron, "#5a4a4a", .4)}"/><path d="M-22 -21h44v3h-44z" fill="{iron}"/><path d="M-13 -20l16 -5l2 3l-14 5zM13 -20l-16 -6l-2 3l14 5z" fill="{N("#7a4c29")}"/></g>')
    for sc, c, du in ((1, "#f0642a", .9), (.72, "#ff9f2e", .7), (.42, "#ffe28a", .55)):
        a = "M0 0C-13 -3 -13 -14 -7 -20C-7 -15 -4 -14 -3 -17C-4 -25 0 -31 3 -35C3 -28 8 -26 8 -19C10 -20 10 -22 10 -24C15 -15 13 -3 0 0Z"
        b = "M0 0C-13 -3 -14 -12 -9 -22C-7 -16 -5 -13 -2 -18C-5 -27 -2 -33 0 -38C3 -30 7 -25 9 -17C10 -19 12 -21 11 -27C14 -14 13 -3 0 0Z"
        p.append(motion(f'<g transform="translate(404 442) scale({sc})"><path d="{a}" fill="{c}"><animate attributeName="d" values="{a};{b};{a}" dur="{du}s" repeatCount="indefinite"/></path></g>'))
    p.append(HO.dog(438, 466, 1.25, "#c8944a", dark, -1))
    # the table: a draped cloth, champagne on ice, coupes, a yule log, macarons, a candle
    cl, cs = N("#fdfaf5"), N("#d8cfe0")
    p.append(f'<ellipse cx="578" cy="469" rx="54" ry="5" fill="{mix(shore2, shade, .4)}"/><path d="M536 424H620L627 464q-5 4 -10 0t-11 1t-11 0t-11 1t-11 -1t-11 0t-11 0t-11 0t-10 -1z" fill="{cl}"/>'
             f'<path d="M546 426q-5 20 -6 38M558 426l-3 39M572 426l-1 40M586 426l2 40M600 426l5 39M611 426q5 18 7 38" stroke="{cs}" stroke-width="1.8" fill="none"/><path d="M536 424l-1.3 8h87l-1.5 -8z" fill="{cs}" opacity=".7"/>'
                 f'<ellipse cx="578" cy="424" rx="43" ry="5" fill="{mix(cl, "#ffffff", .5) if not dark else mix(cl, "#ffffff", .15)}"/>'
             f'<path d="M541 440q10 8 19 0t19 0t19 0t18 0" stroke="{N("#c9a24a")}" stroke-width="1.3" fill="none"/>')
    gl, met, met2 = N("#eaf2f8"), N("#dfe5ec"), N("#98a4b2")
    p.append(f'<g transform="translate(556 424)"><path d="M3 -17L10 -42l5 1.500L9 -14z" fill="{N("#1f5a3c")}"/><path d="M10 -42l1.5 -7l5 1.300l-1.5 7z" fill="{N("#e2b84a")}"/>'
        f'<path d="M5.5 -26l6.5 2" stroke="{N("#f3e6c0")}" stroke-width="5"/><path d="M-9 -18H13L10 0H-6Z" fill="{met}"/><path d="M5 -18h8L10 0H4z" fill="{met2}"/><ellipse cx="2" cy="-18" rx="11" ry="2.6" fill="{met2}"/>'
            f'<path d="M-7 -19l4 -3l4 2l3 -3l2 4zM-5 -20l3 -1" fill="{gl}" stroke="#fff" stroke-width=".5"/><path d="M-9 -14q-4 0 -3 4q1 2 4 2M13 -14q4 0 3 4q-1 2 -4 2" stroke="{met2}" stroke-width="1.5" fill="none"/></g>'
             + "".join(f'<g transform="translate({x} 426)"><path d="M-3 0h6M0 0v-7" stroke="{gl}" stroke-width="1.1"/><path d="M-3.4 -20h6.800l-1.2 11q-2.2 3 -4.4 0z" fill="#ffd976"/>'
                 f'<path d="M-3.6 -23h7.200l-1.4 14q-2.2 3 -4.4 0z" fill="none" stroke="{gl}" stroke-width=".9"/><path d="M-1 -12v.1M1 -15v.1M0 -18v.1" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/></g>' for x in (577, 586))
             + f'<g transform="translate(606 425)"><ellipse cx="-1" cy="0" rx="15" ry="2.6" fill="{met}"/><path d="M-13 -9H8a4.5 4.5 0 0 1 0 9H-13z" fill="{N("#6a3d24")}"/>'
                 f'<ellipse cx="-13" cy="-4.5" rx="3" ry="4.5" fill="{N("#e6c79a")}"/><path d="M-13 -7.500a1.8 3 0 1 0 1.5 4" stroke="{N("#6a3d24")}" stroke-width=".9" fill="none"/>'
                     f'<path d="M-9 -7h15M-7 -4h16M-9 -1.500h14" stroke="{N("#8d5a38")}" stroke-width=".9"/><path d="M-11 -9.500q5 -2 10 -.6t10 .4q-8 2.5 -20 .2z" fill="{edge}"/>'
                         f'<path d="M1 -10l-3 -4l4 1zM1 -10l4 -3.500l-.5 3.800z" fill="{N("#3f8456")}"/><circle cx="1.5" cy="-10.5" r="1.2" fill="{N("#d23b3b")}"/></g>'
             f'<path d="M542 424v-12h4v12z" fill="{N("#f3e9da")}"/><path d="M542.5 411q-.8 -4 1.5 -7q2.3 3 1.5 7z" fill="#ffb03c"/>')
    # the family in winter coats
    def flute(hr, hl, u):
        x, y = hr
        return (f'<path d="M{f(x)} {f(y + 2)}v-9" stroke="{gl}" stroke-width="1.3"/><path d="M{f(x - 2.8)} {f(y - 17)}h5.600l-1 9q-1.8 2.6 -3.6 0z" fill="#ffd976"/>'
            f'<path d="M{f(x - 3.2)} {f(y - 21)}h6.400l-1.4 13q-1.8 2.6 -3.6 0z" fill="none" stroke="{gl}" stroke-width=".9"/>'
                f'<path d="M{f(x - .8)} {f(y - 11)}v.1M{f(x + .8)} {f(y - 14)}v.1M{f(x)} {f(y - 18)}v.1" stroke="#fff" stroke-width="1.1" stroke-linecap="round"/>')
    def spark(hr, hl, u):
        x, y = hr[0] + 6, hr[1] - 17
        rs = random.Random(3)
        rays = "".join(f"M{f(x + math.cos(a) * 2)} {f(y + math.sin(a) * 2)}L{f(x + math.cos(a) * d)} {f(y + math.sin(a) * d)}" for a, d in ((j * math.pi / 11 + rs.uniform(-.1, .1), rs.uniform(6, 15)) for j in range(22)))
        dots = "".join(f"M{f(x + math.cos(a) * d)} {f(y + math.sin(a) * d)}h.1" for a, d in ((rs.uniform(0, 6.28), rs.uniform(9, 19)) for _ in range(20)))
        return (f'<path d="M{f(hr[0])} {f(hr[1] + 2)}L{f(x)} {f(y)}" stroke="#8a8a90" stroke-width="1.2"/><path d="{rays}" stroke="{"#ffd34d" if dark else "#f0a51e"}" stroke-width=".9" stroke-linecap="round"/>'
            f'<path d="{dots}" stroke="{"#fff2b8" if dark else "#e8850e"}" stroke-width="1.5" stroke-linecap="round"/>'
                f'<path d="M{f(x - 4)} {f(y)}h8M{f(x)} {f(y - 4)}v8M{f(x - 2.5)} {f(y - 2.5)}l5 5M{f(x + 2.5)} {f(y - 2.5)}l-5 5" stroke="#fffbe6" stroke-width="1.3" stroke-linecap="round"/>')
    F = PE.figure
    p.append(F(512, 466, 132, "#a02c46", "#2a2a3e", "#f0c8a0", "#5a321a", pose=("raise", "down"), coat=-26, hair_style="long", hat="bonnet", hat_color="#f1e2c4", scarf="#f1e2c4", belt="#5a1a28", shoes="#3a2420", dark=dark, cast=False, hold=flute))
    p.append(F(646, 466, 142, "#2f4a6a", "#26262f", "#d8a880", "#2a1a14", pose=("raise", "down"), coat=-34, scarf="#c8383a", hat="bonnet", hat_color="#7d8b9a", shoes="#2a201c", dark=dark, cast=False, hold=flute))
    p.append(F(684, 472, 88, "#e0852c", "#2f4a7a", "#f0c8a0", "#6a3a1a", kind="child", pose=("raise", "down"), coat=-34, hat="bonnet", hat_color="#3a9a68", scarf="#f0d8a0", shoes="#5a3420", dark=dark, cast=False, hold=spark))
    p.append(S.veil(dark))
    # shells over everything in the sky, then light snow and a little confetti
    still = 0 if S.LAYER == "motion" else 1
    for i, (x, y, rr, n, kind, ci, c2, dl) in enumerate(shells):
        c = (gold if dark else "#e89a1e") if kind == "willow" else cols[ci]
        p.append(burst(r, i, x, y, rr, n, kind, c, cols[c2], dl, still))
    r = random.Random(123)
    p.append("".join(falling(f'<circle r="{f(r.uniform(.9, 1.9))}" fill="#fff" opacity=".9"/>', r.uniform(X0, 740), r.uniform(-40, 20), r.uniform(12, 20), r.uniform(0, 20), spin=False) for _ in range(34)))
    cf = ["M-2 -1.300h4v2.600h-4z", "M-3 0q1.5 -3 3 0t3 0", "M-1.5 -1.500l3 1l-1 2.500z"]
    p.append("".join(falling(f'<path d="{cf[j % 3]}" ' + (f'stroke="{cols[j % 5]}" stroke-width="1.3" fill="none"' if j % 3 == 1 else f'fill="{cols[j % 5]}"')
        + '/>', r.uniform(420, 730), r.uniform(-40, 10), r.uniform(9, 14), r.uniform(0, 14), y1=404) for j in range(14)))
    return S.svg("".join(p), "".join(defs))

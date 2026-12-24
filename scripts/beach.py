"""Summer: children building a sandcastle at the water's edge; in the evening only the castle and their toys remain."""
from __future__ import annotations

import random

import holidays as HO
import people as PE

from scenery import _blend as mix
from scenery import f


def castle(dark, N):
    s, lt, sh, dk = N("#e6bd78"), N("#f6dba4"), N("#c4924e"), N("#9a6c36")
    r = random.Random(4)
    o = [f'<g transform="translate(606 456)"><ellipse cx="4" cy="9" rx="86" ry="11" fill="{sh}" opacity=".45"/>'
         # the moat, its water and the heaped sand round it
         f'<path d="M-78 6Q-70 -5 0 -6T80 6Q76 18 0 19T-78 6Z" fill="{mix(sh, dk, .35)}"/><path d="M-70 7Q-62 -1 0 -2T72 7Q66 15 0 16T-70 7Z" fill="{N("#4fa9cf")}"/>'
             f'<path d="M-58 9q10 -3 18 0t16 -.5M22 12q12 -3 22 -1M-20 13q8 -2 14 0" stroke="#fff" stroke-width="1.1" fill="none" opacity=".7"/>'
         f'<path d="M-60 5Q-50 -9 0 -10T62 5Q50 12 0 12T-60 5Z" fill="{s}"/><path d="M-60 5Q-50 -9 0 -10" stroke="{lt}" stroke-width="2" fill="none"/>']

    def tower(x, w, top, base, n):
        a = w * .08
        cw = w / (2 * n - 1)
        cr = "".join(f"M{f(x - w / 2 - 1.5 + k * (w + 3) / (n - .5) * 1)} {top}v-6h{f(cw * 1.15)}v6z" for k in range(n))
        return (f'<path d="M{f(x - w / 2)} {top}H{f(x + w / 2)}L{f(x + w / 2 + a)} {base}Q{x} {base + 5} {f(x - w / 2 - a)} {base}Z" fill="{s}"/>'
            f'<path d="M{f(x + w * .1)} {top}H{f(x + w / 2)}L{f(x + w / 2 + a)} {base}Q{f(x + w * .3)} {base + 3} {f(x + w * .12)} {base + 3}Z" fill="{sh}" opacity=".75"/>'
                f'<path d="M{f(x - w / 2 + 2)} {top + 4}L{f(x - w / 2 - a + 2.5)} {base - 1}" stroke="{lt}" stroke-width="2.6" opacity=".9"/><path d="M{f(x - w / 2 - 2)} {top - 1}h{w + 4}v5h{-w - 4}z" fill="{s}"/>'
                    f'<path d="M{f(x - w / 2 - 2)} {top + 4}h{w + 4}" stroke="{dk}" stroke-width="1" opacity=".6"/><path d="{cr}" fill="{s}"/><path d="{cr}" fill="{lt}" opacity=".35"/>')

    o.append(tower(0, 32, -62, -4, 4))                                   # the keep
    o.append(f'<path d="M-44 -26h88v32q-44 8 -88 0z" fill="{s}"/><path d="M-44 -26h88v4h-88z" fill="{lt}" opacity=".7"/><path d="{"".join(f"M{x} -26v-5h6v5z" for x in range(-42, 42, 11))}" fill="{s}"/>'
        f'<path d="M4 -22h40v28q-20 4 -40 4z" fill="{sh}" opacity=".35"/>')
    o.append(tower(-46, 24, -40, 6, 3) + tower(46, 24, -40, 6, 3))
    o.append(f'<path d="M-9 9V-8Q0 -20 9 -8V9Q0 11 -9 9Z" fill="{dk}"/><path d="M-9 -8Q0 -20 9 -8" stroke="{lt}" stroke-width="2" fill="none"/><path d="M-8 9L-10 18H10L8 9z" fill="{N("#b98253")}"/>'
        f'<path d="M-9 12h18M-9.5 15h19" stroke="{N("#7a4c29")}" stroke-width=".9"/>')
    o.append("".join(f'<path d="M{x} {y}q2 -4 4 0v5h-4z" fill="{dk}"/>' for x, y in ((-2, -48), (-9, -36), (5, -36), (-48, -28), (44, -28), (-48, -14), (44, -14))))
    # shells, pebbles and grains pressed in the walls
    o.append("".join(f'<path d="M{x} {y}q-4 -1 -4 -4q4 -4 8 0q0 3 -4 4z" fill="{N(c)}"/>'
        f'<path d="M{x} {y}v-5.500M{x} {y}l-2.5 -4.5'
            f'M{x} {y}l2.5 -4.5" stroke="{N("#a8785a")}" stroke-width=".5"/>' for x, y, c in ((-28, -10, "#fbe9dc"), (-20, -10, "#f3b9a4"), (20, -10, "#fbe9dc"), (28, -10, "#f3cfa4"), (0, -23, "#f3b9a4"))))
    gr = "".join(f"M{f(r.uniform(-56, 56))} {f(r.uniform(-38, 8))}h.1" for _ in range(70))
    o.append(f'<path d="{gr}" stroke="{dk}" stroke-width="1" stroke-linecap="round" opacity=".45"/>')
    # flags on lolly sticks
    for x, y, c in ((0, -68, "#e2453f"), (-46, -46, "#2f86c9"), (46, -46, "#f2b52e")):
        o.append(f'<path d="M{x} {y + 6}v-21" stroke="{N("#8a5a3a")}" stroke-width="1.5"/><path d="M{x} {y - 15}q6 -3 9 0t8 0l-3 4.500l3 4.500q-4 2 -8 0t-9 0z" fill="{N(c)}"/>')
    o.append("</g>")
    return "".join(o)


def bucket(x, y, c, N, s=1, sand=True):
    a, b = N(c), mix(N(c), "#000000", .2)
    return (f'<g transform="translate({f(x)} {f(y)}) scale({s})"><path d="M-9 -17H9L6.5 0H-6.500Z" fill="{a}"/><path d="M2 -17H9L6.5 0H1.500Z" fill="{b}"/><path d="M-10 -19H10v3.500H-10z" fill="{mix(a, "#ffffff", .3)}"/>'
            + (f'<path d="M-8.5 -19q3 -5 8 -5t9 5z" fill="{N("#e6bd78")}"/>' if sand else "") + f'<path d="M-9 -17Q0 -36 9 -17" stroke="{N("#f7f4ec")}" stroke-width="1.5" fill="none"/>'
                f'<path d="M-5 -9l2 -3l2 3l-2 2zM2 -9l2 -3l2 3l-2 2z" fill="#fff" opacity=".7"/></g>')


def spade(x, y, rot, c, N, s=1):
    a = N(c)
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})"><path d="M-1.3 0V-26h2.600V0z" fill="{N("#c9975e")}"/><path d="M-5 -29h10v3h-10z" fill="{a}"/>'
            f'<path d="M-5.5 -2h11v8q-2 6 -5.5 8q-3.5 -2 -5.5 -8z" fill="{a}"/><path d="M0 0v11" stroke="#000" stroke-width="1.2" opacity=".18"/></g>')


def beach(dark):
    N = lambda c: HO.nightc(c, dark)  # noqa: E731
    SK = PE.SKINS
    o = []
    # footprints from the sea, wet dug sand, starfish and shells
    o.append(f'<path d="{"".join(f"M{f(486 + k * 7.5)} {f(414 + k * 5.2 + (k % 2) * 4)}a2.8 1.5 24 1 0 5 1.500a2.8 1.5 24 1 0 -5 -1.5" for k in range(8))}" fill="{N("#b98a4a")}" opacity=".5"/>')
    o.append(f'<ellipse cx="606" cy="462" rx="122" ry="14" fill="{N("#d2a35e")}" opacity=".45"/>')

    def skin(i):
        return PE.nightc(SK[i], dark, .18)

    # a girl bringing a bucket of water back from the sea
    if not dark:
        o.append(PE.figure(500, 456, 84, "#f27a8a", SK[0], SK[0], "#c98a3a", kind="child", pose=("down", "out"), dress=-34, sleeves="bare", hair_style="braids", hat="straw", shoes=SK[0], dark=dark,
                       hold=lambda hr, hl, u: bucket(hr[0], hr[1] + 21, "#2f86c9", N, .95, False)))
    o.append(castle(dark, N))

    def kneeling(x, y, h, top, short, sk, hair, pose, face, **kw):
        """A child on their knees: the upper body of a figure over folded legs."""
        u = h / 100
        cid = f"kn{x}"
        cut = y - 9 * u
        body = PE.figure(x, y + 27 * u, h, top, short, sk, hair, kind="child", pose=pose, shoes=sk, dark=dark, cast=False, **kw)
        sc, sd = skin(SK.index(sk)), mix(skin(SK.index(sk)), "#000000", .18)
        k = face
        return (f'<ellipse cx="{x}" cy="{f(y + 2)}" rx="{f(20 * u)}" ry="{f(4 * u)}" fill="#000" opacity=".18"/>'
            f'<path d="M{f(x - k * 4 * u)} {f(y - 5 * u)}Q{f(x - k * 18 * u)} {f(y - 8 * u)} {f(x - k * 21 * u)} {f(y - 1 * u)}Q{f(x - k * 21 * u)} {f(y + 2 * u)} {f(x - k * 16 * u)} {f(y + 1.6 * u)}H{f(x + k * 6 * u)}Z" fill="{sd}"/>'
                f'<clipPath id="{cid}"><path d="M{x - 80} {f(y - 200)}h160V{f(cut)}h-160z"/></clipPath><g clip-path="url(#{cid})">{body}</g>'
                f'<path d="M{f(x - 8.5 * u)} {f(cut - 8 * u)}H{f(x + 8.5 * u)}Q{f(x + k * 15 * u)} {f(y - 10 * u)} {f(x + k * 14 * u)} {f(y - 2 * u)}Q{f(x + k * 12 * u)} {f(y + 2 * u)} {f(x + k * 5 * u)} '
                    f'{f(y + 1.5 * u)}Q{f(x - k * 9 * u)} {f(y + 1 * u)} {f(x - k * 10 * u)} {f(y - 6 * u)}Z" fill="{sc}"/>'
                f'<path d="M{f(x - 9 * u)} {f(cut - 9 * u)}H{f(x + 9 * u)}Q{f(x + k * 12 * u)} {f(y - 12 * u)} {f(x + k * 10.5 * u)} {f(y - 4 * u)}Q{f(x)} {f(y - 1 * u)} {f(x - k * 10 * u)} {f(y - 4 * u)}Z" fill="{N(short)}"/>'
                    f'<path d="M{f(x + k * 1.5 * u)} {f(y - 11 * u)}Q{f(x + k * 6 * u)} {f(y - 9 * u)} {f(x + k * 9 * u)} {f(y - 5 * u)}" stroke="#000" stroke-width="{f(.8 * u)}" opacity=".2" fill="none"/>')
    if dark:  # the children have gone home: their spade and buckets stay by the castle
        o.append(spade(552, 462, 14, "#e2453f", N, 1) + bucket(682, 470, "#3a9a5a", N, .9) + bucket(516, 462, "#2f86c9", N, .95, False))
    else:
        o.append(kneeling(548, 470, 92, "#2fa08c", "#2b4f86", SK[3], "#1c1410", ((4, -58), (9, -52)), 1, sleeves="bare", hat="cap", hat_color="#e2453f",
                      hold=lambda hr, hl, u: spade(hl[0] + 3, hl[1] + 14, -16, "#e2453f", N, .85)))
        o.append(kneeling(676, 472, 84, "#f2b52e", "#c8483c", SK[1], "#7a4a24", ((8, -60), (2, -50)), -1, sleeves="bare", hair_style="ponytail",
                      hold=lambda hr, hl, u: bucket(hr[0] - 2, hr[1] + 8, "#3a9a5a", N, .7)))
    # toys left in the sand
    o.append(bucket(478, 472, "#f2b52e", N, 1) + spade(462, 466, 62, "#2f86c9", N, .9))
    o.append(f'<path d="M584 476q-5 -1 -5 -4h12q0 3 -7 4zM636 477l3 -7l3 7z" fill="{N("#e6bd78")}"/>'
        f'<g transform="translate(700 470)"><path d="M0 -8l2.3 5l5.5 .6l-4 3.700l1.1 5.400L0 4l-4.9 2.700l1.1 -5.400l-4 -3.700l5.5 -.6z" fill="{N("#ef7f5a")}"/>'
            f'<path d="M0 -4v.1M2 0v.1M-2 0v.1M0 2v.1" stroke="#fff" stroke-width="1.2" stroke-linecap="round" opacity=".7"/></g>'
             + "".join(f'<path d="M{x} {y}q-4 -1 -4 -4q4 -4 8 0q0 3 -4 4z" fill="{N(c)}"/>'
                 f'<path d="M{x} {y}v-5M{x} {y}l-2.4 -4M{x} {y}l2.4 -4" stroke="{N("#a8785a")}" stroke-width=".5"/>' for x, y, c in ((432, 436, "#fbe9dc"), (446, 470, "#f3b9a4"), (300, 440, "#fbe9dc"), (720, 440, "#f3cfa4"))))
    return "".join(o)

"""The boats of Summer, drawn like the houses (houses.py): in their own units, by day and by night, placed with
`art()`. They float: the origin is on the waterline, the hull stops there, and the sea below mirrors it.
"""
from __future__ import annotations

from houses import DRAWINGS, Ink, Rng, n, oval, rect


def quad(p0, p1, p2, t) -> tuple[float, float]:
    """A point of a quadratic curve."""
    return tuple(a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t for a, b, c in zip(p0, p1, p2, strict=True))


def seams(luff, leech, ts) -> str:
    """The seams of a sail, from its luff to its leech, sagging a little with the wind in it."""
    out = []
    for t in ts:
        (a, b), (c, d) = quad(*luff, t), quad(*leech, t)
        out.append(f"M{n(a)} {n(b)}Q{n((a + c) / 2)} {n((b + d) / 2 + 9)} {n(c)} {n(d)}")
    return "".join(out)


def mirror(seed, rows, bands) -> str:
    """The reflection: short strokes of the colours above, sparser and fainter as they come nearer."""
    r, out = Rng(seed), []
    for k in range(rows):
        ink = Ink()
        for x0, x1, color, last in bands:
            if k < last:
                for _ in range(2):
                    a = x0 + r() * (x1 - x0) * .5
                    ink.add(color, f"M{n(a)} {n(9 + k * 11 + r() * 5)}q{n((x1 - x0) * .13)} -3 {n((x1 - x0) * .26)} 0t{n((x1 - x0) * .22)} 0")
        out.append("".join(f'<path d="{"".join(d)}" stroke="{c}" stroke-width="4.5" stroke-linecap="round" fill="none" opacity="{n(.6 - k * .05)}"/>' for c, d in ink.d.items()))
    return "".join(out)


def sloop(on: bool) -> str:
    """A cruising sloop of some ten metres under full sail, its bow to the left: 420 long, mast 530 high."""
    u, wood, metal, wire = "bs", "#9a6b42", "#c3cad2", "#5b6673"
    hull = "M-214 -45Q-30 -23 197 -35L190 3H-184Q-203 -20 -214 -45Z"
    # genoa: behind the mast, a darker band along its leech and foot against the sun
    head, tack, clew = (-29, -466), (-205, -56), (22, -82)
    luff, leech = (head, (-128, -258), tack), (head, (-22, -250), clew)
    genoa = f"M{head[0]} {head[1]}Q-128 -258 {tack[0]} {tack[1]}Q-84 -58 {clew[0]} {clew[1]}Q-22 -250 {head[0]} {head[1]}Z"
    front = (f'<path d="{genoa}" fill="#e07a40"/><path d="M-29 -466Q-22 -250 22 -82L4 -78Q-36 -250 -29 -466ZM22 -82Q-84 -58 -205 -56L-198 -70Q-84 -72 16 -98Z" fill="#a8482a"/><path d="{genoa}" fill="url(#{u}belly)"/>'
             f'<path d="{seams(luff, leech, (.24, .38, .5, .61, .71, .8, .88))}" stroke="#8a3c22" stroke-width="1.4" fill="none" opacity=".5"/><path d="M-27 -470L-207 -46" stroke="{wire}" stroke-width="2"/>')
    # mainsail: battens, seams, a row of reef points
    top, foot, end = (-17, -506), (-17, -94), (142, -92)
    edge = (top, (92, -330), end)
    main_sail = "M-17 -506Q92 -330 142 -92Q60 -84 -17 -94Z"
    reef = "".join(f"M{x} {n(-146 + x * .03)}v8" for x in range(0, 128, 16))
    battens = ""
    for t in (.24, .42, .6, .78):
        x, y = quad(*edge, t)
        battens += f"M{n(x)} {n(y)}L{n(x - 26 - 34 * t)} {n(y + 5)}"
    main_part = (f'<path d="{main_sail}" fill="#f6f2e6"/><path d="{main_sail}" fill="url(#{u}belly)"/><path d="{seams((top, (-17, -300), foot), edge, (.18, .3, .41, .51, .6, .69, .77, .85, .92))}" stroke="#a9a08c"'
             ' stroke-width="1.2" fill="none" opacity=".7"/>'
                 f'<path d="{battens}" stroke="#c9c1ab" stroke-width="4" stroke-linecap="round"/><path d="{reef}M-14 -147L133 -143" stroke="#a9a08c" stroke-width="1.6"/><path d="M-17 -506Q92 -330 142 -92" stroke="#ffffff"'
             ' stroke-width="2" fill="none" opacity=".8"/>')
    spars = (f'<path d="M-24 -46V-524H-17V-46Z" fill="{metal}"/><path d="M-19.5 -46V-524H-17V-46Z" fill="#7d8894"/><path d="M-20 -88H150v8H-20Z" fill="{metal}"/><path d="M-20 -82H150v2H-20Z" fill="#7d8894"/>'
             f'<path d="M-36 -300H-4M-32 -404H-8" stroke="{metal}" stroke-width="3.4"/><path d="M-20 -520L-36 -300L-34 -33M-20 -520L-4 -300L-6 -33M-20 -404L-14 -33M-17 -522L194 -40M118 -80L128 -34M126 -80L136 -34" stroke="{wire}"'
             ' stroke-width="1.5" fill="none"/>'
             f'<path d="M-21 -524v-14" stroke="{wire}" stroke-width="2"/><path d="M-20 -538q14 -5 22 0t20 1l-9 7q-12 3 -19 0t-14 1Z" fill="#d23b3b"/>' + (f'<path d="{oval(-20.5, -527, 4, 4)}" fill="#fff0a0"/>' if on else ""))
    # hull: shaded planks, a stripe under the deck, boot top and antifouling at the water
    body = (f'<path d="{hull}" fill="#fbfaf6"/><path d="{hull}" fill="url(#{u}hull)"/><path d="M-210 -38Q-30 -16 196 -28L195.5 -23Q-30 -11 -207 -33Z" fill="#23527c"/>'
            f'<path d="M-193 -8Q0 -3 191.5 -7L190 3H-184Q-189 -2 -193 -8Z" fill="#23527c"/><path d="M-189 -2.5Q0 0 191 -2L190 3H-184Z" fill="#a8482a"/><path d="M-214 -45Q-30 -23 197 -35" stroke="{wood}" stroke-width="4.5"'
             ' stroke-linecap="round" fill="none"/>'
            f'<path d="M-214 -46Q-30 -24 197 -36" stroke="#d9a873" stroke-width="1.2" fill="none"/>')
    pane = "#ffe08a" if on else "#33475c"
    cabin = (f'<path d="M-92 -34Q-84 -52 -66 -54H50Q64 -53 74 -32Z" fill="#f1ede2"/><path d="M-66 -54H50Q58 -53.5 63 -49H-78Q-73 -53 -66 -54Z" fill="{wood}"/><path d="M-70 -37h32v-8h-24q-6 0 -8 8ZM-30 -37h34v-8h-34ZM12 -37h38q-3 -8'
             f' -10 -8h-28Z" fill="{pane}"/>'
             + ("" if on else '<path d="M-62 -38l6 -6h6l-6 6zM-22 -38l6 -6h6l-6 6zM20 -38l6 -6h6l-6 6z" fill="#a9c4d8" opacity=".7"/>')
             + '<path d="M44 -52Q54 -74 82 -70Q88 -52 88 -33H60Q58 -46 44 -52Z" fill="#23415f"/><path d="M54 -62Q64 -70 80 -68L82 -56Q68 -58 58 -52Z" fill="#a9c4d8" opacity=".6"/>')
    # two people in the cockpit: one at the wheel, one watching the sails
    crew = ('<path d="M108 -32V-54Q110 -62 118 -62Q127 -61 128 -52V-32Z" fill="#c23b38"/><path d="M125 -55L140 -47L139 -42L121 -47Z" fill="#a52f2d"/><path d="M114.5 -61h7v-6h-7z" fill="#c98f68"/>'
            f'<path d="{oval(118, -71, 6.5, 7.5)}" fill="#dba27a"/><path d="M111 -72Q111 -81 119 -80.5Q126 -80 126 -73H108Z" fill="#f1ede2"/>'
            '<path d="M155 -32V-57Q157 -66 165 -66Q174 -65 175 -56V-32Z" fill="#e6b13a"/><path d="M157 -58L142 -50L143 -45L161 -49Z" fill="#c99526"/><path d="M161 -65h7v-6h-7z" fill="#b77d58"/>'
            f'<path d="{oval(164.5, -75, 6.5, 7.5)}" fill="#c98f68"/><path d="M158 -76Q157 -85 165 -84.5Q173 -84 172 -72Q169 -78 158 -76Z" fill="#4a3020"/>'
            f'<path d="M141 -32V-46" stroke="{wire}" stroke-width="3"/><path d="M141 -58V-34" stroke="#2b313c" stroke-width="3.4" stroke-linecap="round"/>')
    posts = [(-196, -43), (-160, -39), (-118, -36), (-74, -33), (-30, -32), (14, -31), (58, -31), (102, -32), (146, -33), (190, -35)]
    rail = (f'<path d="{"".join(f"M{x} {y}v-24" for x, y in posts)}" stroke="{metal}" stroke-width="2"/><path d="M-196 -67L-160 -63L-118 -60L-74 -57L-30 -56L14 -55L58 -55L102 -56L146 -57L190 -59M-196 -55L-118 -48L-30 -44L58 -43L146'
             f' -45L190 -47" stroke="{wire}" stroke-width="1.1" fill="none"/>'
            f'<path d="M-208 -45Q-212 -66 -196 -67M190 -59Q197 -58 196 -36" stroke="{metal}" stroke-width="3" fill="none"/><path d="M178 -40v-15a6 6 0 0 1 12 0v15" stroke="#e8743a" stroke-width="5" fill="none" stroke-linecap="round"/>')
    water = ('<path d="M-196 5Q-190 -9 -176 -5Q-160 -8 -146 0Q-100 -4 -60 1T20 0T100 1T186 0Q206 -3 226 3Q200 8 160 6T60 7T-60 7T-150 7Q-180 11 -196 5Z" fill="#ffffff" opacity=".85"/>'
             '<path d="M-190 11Q-150 15 -110 12M196 10Q236 6 268 11M214 17Q250 14 290 19M-90 14h40M40 13h52" stroke="#ffffff" stroke-width="3" stroke-linecap="round" fill="none" opacity=".6"/>')
    defs = (f'<linearGradient id="{u}belly"><stop offset="0" stop-color="#1c2430" stop-opacity=".2"/><stop offset=".45" stop-color="#1c2430" stop-opacity="0"/><stop offset=".7" stop-color="#ffffff" stop-opacity=".2"/><stop'
             ' offset="1" stop-color="#1c2430" stop-opacity=".12"/></linearGradient>'
            f'<linearGradient id="{u}hull" x1="0" y1="0" x2="0" y2="1"><stop offset=".3" stop-color="#1c2f48" stop-opacity="0"/><stop offset="1" stop-color="#1c2f48" stop-opacity=".34"/></linearGradient>')
    shine = mirror(29, 9, [(-184, 190, "#fbfaf6", 4), (-150, 20, "#e07a40", 7), (-14, 130, "#f6f2e6", 9)])
    return f"<defs>{defs}</defs>{shine}{front}{main_part}{spars}{cabin}{crew}{body}{rail}{water}"


def lugger(on: bool) -> str:
    """A traditional fishing boat, black and white under tan sails, its bow to the left: 330 long, mast 300 high."""
    hull = "M-168 -52Q0 -20 160 -44L150 3H-150Q-164 -20 -168 -52Z"
    tan, dark = "#a94f30", "#7d3620"
    fore, aft = "M-196 -60L-52 -262Q-40 -150 -46 -66Q-120 -52 -196 -60Z", "M-36 -254L78 -300Q118 -180 138 -74Q50 -62 -34 -72Z"
    return (mirror(47, 6, [(-150, 150, "#2b313c", 4), (-130, 110, tan, 6)])
            + f'<path d="{fore}{aft}" fill="{tan}"/><path d="M-52 -262Q-40 -150 -46 -66L-62 -63Q-60 -150 -52 -262ZM78 -300Q118 -180 138 -74L118 -72Q104 -180 78 -300Z" fill="{dark}" opacity=".7"/>'
            f'<path d="M-84 -218L-46 -200M-120 -168L-43 -140M-156 -116L-44 -96M-36 -204L98 -240M-35 -154L114 -184M-34 -108L128 -128" stroke="{dark}" stroke-width="2.4"/>'
            f'<path d="M-44 -40V-306" stroke="#6b4a2e" stroke-width="7"/><path d="M-40 -250L82 -304M-38 -68L144 -72M-168 -52L-206 -64" stroke="#6b4a2e" stroke-width="5" stroke-linecap="round"/><path d="M-44 -304L-206 -64M-44'
             ' -304L78 -300M-44 -300L-70 -40M-44 -300L-20 -36" stroke="#4a4038" stroke-width="1.8"/>'
            f'<path d="{hull}" fill="#2b313c"/><path d="M-167 -47Q0 -14 159 -39L157 -28Q0 -4 -163 -34Z" fill="#f1ede2"/><path d="M-157 -7H152L150 3H-150Z" fill="#7a2f28"/><path d="M-168 -52Q0 -20 160 -44" stroke="#8a6a4a"'
             ' stroke-width="5" fill="none"/>'
            f'<path d="{rect(84, -70, 34, 32)}" fill="#f1ede2"/><path d="{rect(80, -75, 42, 6)}" fill="#23527c"/><path d="{rect(90, -64, 22, 13)}" fill="{"#ffe08a" if on else "#33475c"}"/>'
            '<path d="M-160 4Q-150 -5 -130 0T-50 0T40 1T152 0Q170 -2 186 3Q150 8 80 6T-60 7T-160 4Z" fill="#ffffff" opacity=".85"/>')


DRAWINGS.update(sloop=sloop, lugger=lugger)

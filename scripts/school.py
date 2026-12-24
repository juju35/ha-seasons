"""Back to school: a brick and stone village school, its bell turret, and a paved playground."""
from __future__ import annotations

import math
import random

from houses import art

from scenery import big, f


def school(dark, nightc, blend) -> str:
    N = lambda c: nightc(c, dark)  # noqa: E731
    brick, joint, bdk, stone, sshade, slate, sl2, iron = N("#b8694a"), N("#d9b79a"), N("#94503a"), N("#eee2c8"), N("#cdbd9c"), N("#5b6677"), N("#46505f"), N("#2c323c")
    glass, glass2, frame = N("#9cc4de"), N("#6f9dbd"), N("#fbf9f3")
    d = (f'<pattern id="brk" width="16" height="10" patternUnits="userSpaceOnUse"><rect width="16" height="10" fill="{brick}"/><path d="M0 .4h16M0 5.400h16M4 .4v5M12 5.400v4.6" stroke="{joint}" stroke-width=".8" opacity=".75"/>'
        f'<path d="M4.5 1h7v4h-7z" fill="{bdk}" opacity=".35"/><path d="M12.5 6h3.500v3.500h-3.500zM0 6h4v3.500h-4z" fill="#fff" opacity=".07"/></pattern>'
         f'<pattern id="slt" width="12" height="12" patternUnits="userSpaceOnUse"><rect width="12" height="12" fill="{slate}"/><path d="M0 0v5q3 2 6 0t6 0V0M6 6v5q3 2 6 0M6 6v5q-3 2 -6 0" stroke="{sl2}" stroke-width="1" fill="none"/>'
             f'<path d="M.8 .5h4.500v3h-4.500zM6.8 6.500h4.500v3h-4.500z" fill="#fff" opacity=".09"/></pattern>'
         f'<linearGradient id="lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffedb8"/><stop offset="1" stop-color="#ffc25a"/></linearGradient>'
             f'<linearGradient id="gls" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{blend(glass, "#ffffff", .3)}"/><stop offset=".55" stop-color="{glass}"/><stop offset="1" stop-color="{glass2}"/></linearGradient>')
    o = [f"<defs>{d}</defs>"]
    G = 366

    def win(x, y, w, h, on, arch=False, deco=0):
        """A tall classroom window: stone surround, keystone, sashes, children's paper cut-outs."""
        top = f"M{x} {y + h}V{y}" + (f"Q{x + w / 2} {y - w * .5} {x + w} {y}" if arch else f"H{x + w}") + f"V{y + h}Z"
        ty = y - w * .25 if arch else y
        s = ""
        if arch:
            s += f'<path d="M{x - 6} {y + h}V{y - 1}Q{x + w / 2} {f(y - w * .5 - 11)} {x + w + 6} {y - 1}V{y + h}Z" fill="{stone}"/><path d="M{f(x + w / 2 - 4)} {f(ty - 9)}h8l-1.5 11h-5z" fill="{sshade}"/>'
            s += "".join(f'<path d="M{f(x + w * t)} {f(y - w * t * (1 - t) - 1)}l{f((t - .5) * 5)} -5" stroke="{sshade}" stroke-width=".9"/>' for t in (.12, .28, .72, .88))
        else:
            s += (f'<path d="M{x - 6} {y - 8}h{w + 12}v{h + 8}h{-w - 12}z" fill="{stone}"/>'
                  f'<path d="M{x - 9} {y - 11}h{w + 18}v4h{-w - 18}z" fill="{blend(stone, "#ffffff", .3)}"/><path d="M{x - 6} {y - 7}h{w + 12}" stroke="{sshade}" stroke-width="1"/>')
        s += "".join(f'<path d="M{x - 6} {y + k}h6M{x + w} {y + k}h6" stroke="{sshade}" stroke-width=".9"/>' for k in range(8, int(h), 10))
        s += f'<path d="{top}" fill="url(#{"lit" if on else "gls"})"/>'
        if on:
            s += f'<path d="M{x} {y + h}v-9h{w}v9z" fill="#d98a35" opacity=".45"/><path d="M{x + 4} {y + h - 9}v-6h7v6M{x + w - 11} {y + h - 9}v-6h7v6" fill="#a8622a" opacity=".6"/>'
        else:
            s += f'<path d="M{x + w * .15:.1f} {y + h}L{x + w * .55:.1f} {y}h{w * .2:.1f}L{x + w * .35:.1f} {y + h}z" fill="#fff" opacity=".25"/>'
        cols = ["#e8504a", "#f2b52e", "#4aa564", "#3f86cf", "#a860c0", "#f08a3a"]
        if deco == 1:  # a garland of flags
            s += "".join(f'<path d="M{f(x + 1 + k * w / 5)} {y + h * .3 + (k % 5 in (1, 2, 3)) * 1.5:.1f}h{f(w / 5 - 1)}l{f(-w / 10)} 6z" fill="{N(cols[k])}"/>' for k in range(5))
        elif deco == 2:  # drawings stuck on the lower panes
            s += "".join(f'<path d="M{f(x + 3 + k * w * .5)} {y + h - 17}h10v12h-10z" fill="{N("#fdfaf2")}"/>'
                f'<path d="M{f(x + 5 + k * w * .5)} {y + h - 8}l3 -5l3 5zM{f(x + 10 + k * w * .5)} {y + h - 14}h.1" fill="{N(cols[k * 2])}" stroke="{N(cols[k + 3])}" stroke-width="1.4" stroke-linecap="round"/>' for k in range(2))
        elif deco == 3:  # paper leaves
            s += "".join(f'<path d="M{f(x + 4 + (k * 11) % (w - 8))} {f(y + h * (.35 + .13 * k))}q4 -3 5 1q-1 4 -5 3z" fill="{N(cols[(k * 2 + 1) % 6])}"/>' for k in range(4))
        s += (f'<path d="{top}" fill="none" stroke="{frame}" stroke-width="2.6"/>'
              f'<path d="M{f(x + w / 2)} {f(ty)}V{y + h}M{x} {f(y + h * .3)}H{x + w}M{x} {f(y + h * .64)}H{x + w}" stroke="{frame}" stroke-width="2"/>'
              f'<path d="M{x + 1.5} {f(y + (1 if not arch else 3))}h{w - 3}" stroke="#000" stroke-width="2.4" opacity=".16"/>')
        s += f'<path d="M{x - 9} {y + h}h{w + 18}v5h{-w - 18}z" fill="{blend(stone, "#ffffff", .3)}"/><path d="M{x - 7} {y + h + 5}h{w + 14}v2.500h{-w - 14}z" fill="#000" opacity=".22"/>'
        return s

    # ── wings
    for x0, x1 in ((236, 440), (530, 744)):
        o.append(f'<path d="M{x0} 168H{x1}V{G}H{x0}Z" fill="url(#brk)"/><path d="M{x0} 168H{x1}v9H{x0}z" fill="#000" opacity=".2"/>')
        o.append(f'<path d="M{x0} 254H{x1}v8H{x0}z" fill="{stone}"/><path d="M{x0} 262H{x1}" stroke="#000" stroke-width="1.6" opacity=".22"/><path d="M{x0} {G - 20}H{x1}V{G}H{x0}z" fill="{N("#b9ae9c")}"/>'
            f'<path d="M{x0} {G - 20}H{x1}M{x0} {G - 10}H{x1}{"".join(f"M{x} {G - 20 + (k % 2) * 10}v10" for k, x in enumerate(range(x0 + 8, x1, 12)))}" stroke="{N("#95897a")}" stroke-width="1"/>')
        a, b = (x0 - 12, x1) if x0 < 300 else (x0, x1)
        o.append(f'<path d="M{a} 164L{a + 22 if x0 < 300 else a} 112H{b}V164z" fill="url(#slt)"/><path d="M{a + 20 if x0 < 300 else a} 112H{b}" stroke="{N("#8fa0b2")}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M{a - 2} 163H{b}v6H{a - 2}z" fill="{N("#dcd3c2")}"/><path d="M{a - 2} 164H{b}" stroke="{N("#7d8a98")}" stroke-width="2.6"/>')
        o.append("".join(f'<path d="M{x} 169h5v5h-5z" fill="{sshade}"/>' for x in range(x0 + 4, x1, 12)))
    # chimneys and dormers
    for x in (300, 676):
        o.append(f'<path d="M{x} 84h26v32h-26z" fill="url(#brk)"/><path d="M{x - 3} 80h32v6h-32z" fill="{stone}"/><path d="M{x + 4} 80v-8h6v8zM{x + 15} 80v-8h6v8z" fill="{N("#b0623f")}"/><path d="M{x + 18} 86h8v30h-8z" fill="#000" opacity=".14"/>')
    for x in (272, 368, 600, 710):
        o.append(f'<path d="M{x - 13} 160v-24l13 -13l13 13v24z" fill="{stone}"/><path d="M{x - 18} 139L{x} 120L{x + 18} 139" stroke="{sl2}" stroke-width="4.5" fill="none"/>'
            f'<path d="M{x - 7} 158v-18q7 -8 14 0v18z" fill="url(#{"lit" if dark and x in (368, 600) else "gls"})" stroke="{frame}" stroke-width="1.6"/><path d="M{x} 136v22M{x - 7} 148h14" stroke="{frame}" stroke-width="1.3"/>')
    for k, x in enumerate((250, 308, 366, 566, 624, 682)):
        o.append(win(x, 192, 32, 52, dark and k % 2 == 1, True, (0, 3, 1, 1, 0, 3)[k]))
        o.append(win(x, 284, 32, 54, dark and k % 3 != 1, False, (2, 1, 3, 2, 1, 2)[k]))
    o.append(f'<path d="M430 170V{G}M541 170V{G}" stroke="{N("#8995a1")}" stroke-width="3.5"/><path d="M427 200h6M427 280h6M538 200h6M538 280h6" stroke="{iron}" stroke-width="2"/>')
    # ── the central pavilion, in dressed stone
    o.append(f'<path d="M436 134H534V{G}H436Z" fill="{stone}"/>'
        f'<path d="{"".join(f"M436 {y}h98" for y in range(144, G, 11))}{"".join(f"M{436 + (k * 23 + (y // 11 % 2) * 12) % 98} {y}v11" for y in range(144, G - 8, 11) for k in range(5))}" stroke="{sshade}" stroke-width=".9"/>')
    o.append("".join(f'<path d="M{432 - (k % 2) * 4} {146 + k * 13}h{14 + (k % 2) * 4}v12h-{14 + (k % 2) * 4}z'
        f'M{524} {146 + k * 13}h{14 + (k % 2) * 4}v12h-{14 + (k % 2) * 4}z" fill="{blend(stone, "#ffffff", .28)}" stroke="{sshade}" stroke-width=".8"/>' for k in range(17)))
    o.append(f'<path d="M426 136L485 88L544 136Z" fill="{stone}"/><path d="M438 134L485 97L532 134Z" fill="{blend(stone, sshade, .45)}"/>'
        f'<path d="M422 139L485 87L548 139" stroke="{blend(stone, "#ffffff", .35)}" stroke-width="7" fill="none"/><path d="M422 143L485 91L548 143" stroke="{sshade}" stroke-width="1.5" fill="none"/>'
            f'<path d="M424 136H546v7H424z" fill="{blend(stone, "#ffffff", .35)}"/><path d="M428 143H542v3H428z" fill="#000" opacity=".2"/>')
    # bell turret and flag
    o.append(f'<path d="M470 90V66h30v24z" fill="{stone}"/><path d="M475 90V74q10 -10 20 0v16z" fill="{N("#3a4250") if not dark else "#141a2c"}"/>'
        f'<path d="M485 70v3M480 84q0 -9 5 -10q5 1 5 10l2 2.500h-14z" fill="{N("#d9a53a")}" stroke="{N("#8f6a1e")}" stroke-width=".8"/><circle cx="485" cy="88" r="1.6" fill="{N("#8f6a1e")}"/>'
            f'<path d="M466 64h38v5h-38z" fill="{blend(stone, "#ffffff", .35)}"/><path d="M465 64L485 34L505 64Z" fill="url(#slt)"/><path d="M485 34L505 64H492Z" fill="#000" opacity=".16"/>'
                f'<circle cx="485" cy="32" r="2.6" fill="{N("#d9a53a")}"/><path d="M485 30V18" stroke="{iron}" stroke-width="1.8"/>')
    # clock
    o.append(f'<circle cx="485" cy="119" r="13.5" fill="{N("#d9a53a")}"/><circle cx="485" cy="119" r="11.6" fill="{"#fff3cf" if dark else "#fdfcf8"}"/>'
        f'<path d="{"".join(f"M{f(485 + math.sin(a) * 9)} {f(119 - math.cos(a) * 9)}L{f(485 + math.sin(a) * 10.8)} {f(119 - math.cos(a) * 10.8)}" for a in [k * math.pi / 6 for k in range(12)])}" stroke="#2a2a2a" stroke-width="1.2"/>'
            f'<path d="M485 119L479.5 115.500M485 119L488.5 110.5" stroke="#22262e" stroke-width="1.7" stroke-linecap="round"/><circle cx="485" cy="119" r="1.3" fill="#b23a3a"/>')
    # name, upper windows, door
    o.append(f'<path d="M446 150h78v17h-78z" fill="{blend(stone, "#ffffff", .3)}" stroke="{sshade}" stroke-width="1.2"/>'
        f'<text x="485" y="163.5" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="13" letter-spacing="3" fill="{N("#5a4a34")}">ÉCOLE</text>')
    o.append(win(449, 190, 26, 48, dark, True, 1) + win(495, 190, 26, 48, dark, True, 3))
    o.append(f'<path d="M436 252H534v9H436z" fill="{blend(stone, "#ffffff", .3)}"/><path d="M436 261H534v2.500H436z" fill="#000" opacity=".2"/>')
    dc = N("#2f6f8f")
    o.append(f'<path d="M449 {G - 10}V296Q485 262 521 296V{G - 10}Z" fill="{blend(stone, "#ffffff", .3)}" stroke="{sshade}" stroke-width="1"/><path d="M479 268h12l-2 13h-8z" fill="{sshade}"/>'
        f'<path d="M456 {G - 10}V299Q485 272 514 299V{G - 10}Z" fill="{"#ffd98a" if dark else N("#4a5260")}"/>'
             + (f'<path d="M485 {G - 10}V300h29v{G - 310}z" fill="{N("#6d7b88")}"/>'
                 f'<path d="M489 {G - 10}V322h20v{G - 332}zM492 312h14v6h-14z" fill="{N("#d9cbb0")}"/>' if not dark else f'<path d="M485 {G - 22}h29v12h-29z" fill="#d98a35" opacity=".6"/>')
             + f'<path d="M456 300Q485 274 514 300z" fill="url(#{"lit" if dark else "gls"})"/><path d="M456 300H514M485 283v17M470 288l5 12M500 288l-5 12" stroke="{frame}" stroke-width="2"/>'
                 f'<path d="M456 {G - 10}V301h28V{G - 10}z" fill="{dc}"/><path d="M460 307h20v18h-20zM460 330h20v20h-20z" fill="{blend(dc, "#000000", .22)}"/>'
                     f'<path d="M460 307h20v18h-20zM460 330h20v20h-20z" fill="none" stroke="{blend(dc, "#ffffff", .3)}" stroke-width=".9"/><path d="M481 326v8" stroke="{N("#e6c25a")}" stroke-width="2"/>'
                         f'<path d="M514 {G - 10}L525 {G - 5}V304L514 301z" fill="{blend(dc, "#000000", .15)}"/>')
    o.append(f'<path d="M444 {G - 10}h82v5h-82z" fill="{N("#d8cdb8")}"/><path d="M438 {G - 5}h94v6h-94z" fill="{N("#c8bca4")}"/><path d="M432 {G + 1}h106v6h-106z" fill="{N("#b9ac93")}"/>'
        f'<path d="M444 {G - 9.5}h82M438 {G - 4.5}h94M432 {G + 1.5}h106" stroke="#fff" stroke-width="1" opacity=".5"/>')
    fl = lambda x, s: (f'<path d="M{x} 282l{12 * s} -20" stroke="{iron}" stroke-width="1.6"/><path d="M{x + 12 * s} 262q{5 * s} 4 {6 * s} 10l{-3 * s} 9q{-1 * s} -7 {-8 * s} -9z" fill="{N("#2a4a9a")}"/>'  # noqa: E731
                       f'<path d="M{x + 15 * s} 265q{4 * s} 3 {5 * s} 9l{-2.5 * s} 8q{0 * s} -6 {-5 * s} -8z" fill="{N("#ffffff")}"/><path d="M{x + 18 * s} 268q{3 * s} 3 {3.5 * s} 8l{-2 * s} 7q{0} -5 {-3 * s} -7z" fill="{N("#d82a2a")}"/>')
    o.append(fl(446, -1) + fl(524, 1))
    o.append(f'<path d="M485 19q6 -3 12 0t13 -1v14q-7 3 -13 1t-12 0z" fill="{N("#fff")}"/><path d="M485 19q4 -2 8 -1.300v14.300q-4 -.6 -8 1z" fill="{N("#2a4a9a")}"/><path d="M502 19.500q4 0 8 -1.500v14q-4 1.8 -8 1.600z" fill="{N("#d82a2a")}"/>')
    # wall lanterns, notice board, planters
    for x in (443, 527):
        o.append(f'<path d="M{x - 3.5} 304h7l1.5 11h-10z" fill="{"#ffe9a6" if dark else "#f3ead2"}" stroke="{iron}" stroke-width="1.2"/><path d="M{x - 5} 304l5 -5l5 5z" fill="{iron}"/>')
    o.append(f'<path d="M548 300h13v34h-13z" fill="{N("#7a4c29")}"/><path d="M550 303h9v28h-9z" fill="{N("#c79a66")}"/><path d="M551 305h7v8h-7zM551 316h4v6h-4zM556 318h2.500v9h-2.500z" fill="{N("#fdfaf2")}"/>'
        f'<path d="M552 307h5M552 309.500h4" stroke="{N("#3f86cf")}" stroke-width=".9"/>')
    fc = [N(c) for c in ("#e0483c", "#f2b52e", "#f0a9c8", "#fff6e0", "#a860c0")]
    for x in (404, 556):
        o.append(f'<path d="M{x} {G - 2}l-3 -17h30l-3 17z" fill="{N("#a8623e")}"/>'
            f'<path d="M{x - 5} {G - 22}h34v5h-34z" fill="{N("#c27a50")}"/>' + "".join(f'<path d="M{x + 2 + k * 4} {G - 22}q{(k % 3 - 1) * 3} -8 {(k % 3 - 1) * 4} -{10 + k * 5 % 9}" stroke="{N("#4f8f45")}" stroke-width="2.2" fill="none"/>'
                f'<circle cx="{x + 2 + k * 4 + (k % 3 - 1) * 4}" cy="{G - 33 - k * 5 % 9}" r="3" fill="{fc[k % 5]}"/><circle cx="{x + 1.3 + k * 4 + (k % 3 - 1) * 4}" cy="{G - 34 - k * 5 % 9}" r="1" fill="#fff" opacity=".5"/>' for k in range(6)))
    return "".join(o)


def yard(dark, nightc, blend) -> str:
    """The playground: a wall with railings, setts in perspective, chalk games, leaves, a puddle."""
    N = lambda c: nightc(c, dark)  # noqa: E731
    r = random.Random(31)
    iron, stone = N("#2c323c"), N("#d9cdb4")
    o = []
    # street side on the left: trees behind a brick wall topped with railings, a gate
    o.append("".join(art("green", x, 352, s, dark) for x, s in ((-300, .62), (-90, .55), (60, .5))))
    o.append(f'<path d="M-360 330H236V368H-360Z" fill="url(#brk)"/><path d="M-360 325H236v7H-360z" fill="{stone}"/><path d="M-360 332H236v3H-360z" fill="#000" opacity=".22"/><path d="M-360 358H236v10H-360z" fill="{N("#b9ae9c")}"/>')
    o.append(f'<path d="{"".join(f"M{x} 326V296l0 -4" for x in range(-352, 236, 8))}M-360 300H236M-360 320H236" stroke="{iron}" stroke-width="1.5"/>'
        f'<path d="{"".join(f"M{x - 1.8} 294l1.8 -5l1.8 5z" for x in range(-352, 236, 8))}" fill="{iron}"/>')
    for x in (-200, -10, 226):
        o.append(f'<path d="M{x - 9} 284h18v84h-18z" fill="url(#brk)"/><path d="M{x - 12} 279h24v7h-24z" fill="{stone}"/><path d="M{x - 9} 279l9 -8l9 8z" fill="{blend(stone, "#ffffff", .25)}"/>'
            f'<path d="M{x + 4} 286h5v72h-5z" fill="#000" opacity=".14"/>')
    # ── ground: perspective from a point behind the school
    H, VX = 300, 330
    pt = lambda u, d: (VX + u / d, H + 180 / d)  # noqa: E731
    base, j = N("#c9bba4"), N("#a4967f")
    o.append(f'<path d="M-360 366H720V480H-360Z" fill="{big(base)}"/>')
    tint = {N("#d8ccb6"): [], N("#bcae96"): [], N("#cfc0b0"): [], N("#c2b7a6"): []}
    joints, dd = [], .96
    row = 0
    while dd < 2.74:
        d2 = dd * 1.062
        y1, y2 = H + 180 / dd, H + 180 / d2
        u = -1900 + (row % 2) * 22
        while u < 1100:
            u2 = u + 44
            if VX + u2 / dd > -364 and VX + u / dd < 724:
                gx = 1.1
                q = [(VX + (u + gx) / dd, y1 - .5), (VX + (u2 - gx) / dd, y1 - .5), (VX + (u2 - gx) / d2, y2 + .4), (VX + (u + gx) / d2, y2 + .4)]
                if r.random() < .62:
                    r.choice(list(tint.values())).append("M" + "L".join(f"{round(a)} {f(b)}" for a, b in q) + "Z")
                joints.append(f"M{round(VX + u / dd)} {f(y1)}L{round(VX + u / d2)} {f(y2)}")
            u = u2
        joints.append(f"M-360 {f(y1)}H720")
        dd, row = d2, row + 1
    o += [f'<path d="{"".join(v)}" fill="{c}"/>' for c, v in tint.items()]
    o.append(f'<path d="{"".join(joints)}" stroke="{j}" stroke-width=".9" opacity=".75"/>')
    # a stone kerb and a gutter along the building, moss and grass in the joints
    o.append(f'<path d="M-360 366H720v6H-360z" fill="{stone}"/><path d="M-360 372H720v2.500H-360z" fill="#000" opacity=".2"/><path d="{"".join(f"M{x} 366v6" for x in range(-340, 720, 34))}" stroke="{j}" stroke-width="1"/>')
    # the shade of the school and of the tree
    o.append('<path d="M236 374H720V386Q600 392 540 388L432 389Q300 394 226 386Z" fill="#20283c" opacity=".12"/><path d="M60 376Q180 364 300 378Q350 392 280 402Q170 414 80 402Q10 390 60 376Z" fill="#20283c" opacity=".13"/>')
    gr = "".join(f"M{f(x)} {f(y)}q-1 -3 -3 -4M{f(x)} {f(y)}q0 -4 1 -6M{f(x)} {f(y)}q2 -3 4 -4" for x, y in ((r.uniform(-360, 720), r.choice([374, 375, 376, 390, 404])) for _ in range(46)))
    o.append(f'<path d="{gr}" stroke="{N("#6f9a4a")}" stroke-width="1.2" fill="none" stroke-linecap="round"/>')
    # cast-iron grate round the tree, a bench, a pile of leaves
    o.append(f'<ellipse cx="170" cy="376" rx="46" ry="8" fill="{N("#4b4f57")}"/><ellipse cx="170" cy="376" rx="30" ry="5" fill="{N("#6b4a34")}"/>'
        f'<path d="{"".join(f"M{f(170 + math.cos(a) * 31)} {f(376 + math.sin(a) * 5.2)}L{f(170 + math.cos(a) * 45)} {f(376 + math.sin(a) * 7.8)}" for a in [k * math.pi / 14 for k in range(28)])}" stroke="{N("#8d929b")}" stroke-width="1.3"/>')
    # hopscotch in the same perspective, its squares coloured in chalk
    def quad(u0, u1, d0, d1):
        a, b, c, e = pt(u0, d0), pt(u1, d0), pt(u1, d1), pt(u0, d1)
        return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in (a, b, c, e)) + "Z"
    ch = "#ffffff" if not dark else "#d5dbea"
    cc = ["#f08a9a", "#f6cf5a", "#8ccf8a", "#8abcf0", "#c9a2ea", "#f5a860"]
    U, dv, cells = -250, 1.0, []
    for cs in ([0], [0], [-.5, .5], [0], [-.5, .5], [0]):
        d1 = dv * 1.118
        cells += [(U + (c - .5) * 58, U + (c + .5) * 58, dv, d1) for c in cs]
        dv = d1
    n = 0
    for u0, u1, d0, d1 in cells:
        n += 1
        x, y = pt((u0 + u1) / 2, (d0 * d1) ** .5)
        q = quad(u0, u1, d0, d1)
        o.append(f'<path d="{q}" fill="{N(cc[n % 6])}" opacity=".5"/><path d="{q}" fill="none" stroke="{ch}" stroke-width="{f(2.4 / d0)}" stroke-dasharray="9 .8 14 .6"/>'
            f'<text transform="translate({f(x)} {f(y + 4.6 / d0)}) scale(1 .56)" text-anchor="middle" font-family="Comic Sans MS,Chalkboard SE,sans-serif" font-weight="700" font-size="{f(24 / d0)}" fill="{ch}">{n}</text>')
    a, b = pt(U - 44, dv), pt(U + 44, dv)
    o.append(f'<path d="M{f(a[0])} {f(a[1])}Q{f((a[0] + b[0]) / 2)} {f(a[1] - 15)} {f(b[0])} {f(b[1])}Z" fill="{N("#8abcf0")}" opacity=".5"/>'
        f'<path d="M{f(a[0])} {f(a[1])}Q{f((a[0] + b[0]) / 2)} {f(a[1] - 15)} {f(b[0])} {f(b[1])}Z" fill="none" stroke="{ch}" stroke-width="1.5"/><path d="M{f(pt(U + 14, 1.04)[0])} {f(pt(U, 1.05)[1])}l5 -3l6 1l1 3l-6 2z" fill="{N("#7d8590")}"/>')
    # chalk drawings, sticks of chalk, marbles
    o.append(f'<g fill="none" stroke-linecap="round" stroke-width="1.8" opacity=".9"><g stroke="{N("#f6cf5a")}"><path d="M252 440a11 5.5 0 1 0 22 0a11 5.5 0 1 0 -22 0M263 431v-4M263 449v4M247 440h-6M279 440h6M252 434l-4 -3'
        f'M274 434l4 -3M252 446l-4 3M274 446l4 3"/></g>'
             f'<path d="M304 458l3 -14h26l5 14zM304 444l15 -9l18 9zM316 458l1 -8h7l1 8" stroke="{ch}"/><path d="M352 462q-1 -6 2 -11M354 451q-7 -2 -4 -5q4 -1 4 3q2 -5 6 -3q2 4 -5 5q6 1 4 4q-4 1 -5 -4" stroke="{N("#f08a9a")}"/>'
                 f'<path d="M286 464q12 3 24 0" stroke="{N("#8ccf8a")}"/></g>'
             f'<path d="M340 470l9 -2" stroke="{ch}" stroke-width="2.6" stroke-linecap="round"/><path d="M354 473l8 1" stroke="{N("#f08a9a")}" stroke-width="2.6" stroke-linecap="round"/>'
                 f'<path d="M368 468l7 -3" stroke="{N("#8abcf0")}" stroke-width="2.6" stroke-linecap="round"/>')
    o.append("".join(f'<ellipse cx="{x + 1.5}" cy="{y + 2}" rx="3" ry="1.2" fill="#000" opacity=".2"/><circle cx="{x}" cy="{y}" r="2.5" fill="{N(c)}"/>'
        f'<circle cx="{x - .8}" cy="{y - .9}" r=".8" fill="#fff"/>' for x, y, c in ((398, 440, "#3f86cf"), (406, 444, "#4aa564"), (411, 438, "#e8504a"), (391, 446, "#f2b52e"))))
    # a puddle with the sky in it
    o.append(f'<path d="M-30 452Q-44 442 -12 438T46 436T92 444T74 456T20 460T-30 452Z" fill="{N("#8fbfe0")}"/><path d="M-30 452Q-44 442 -12 438T46 436T92 444Q60 440 34 441T-30 452Z" fill="{N("#5f7f98")}" opacity=".55"/>'
        f'<path d="M4 452q10 -4 22 -2t20 -2M50 452h18" stroke="#fff" stroke-width="1.6" opacity=".6" fill="none" stroke-linecap="round"/>')
    # drain, ball, satchel and scooter
    o.append(f'<path d="M430 398h34l3 8h-41z" fill="{N("#4b4f57")}"/><path d="{"".join(f"M{433 + k * 5} 399l-.6 6" for k in range(7))}" stroke="{N("#23262c")}" stroke-width="2"/>')
    o.append(f'<ellipse cx="372" cy="417" rx="13" ry="3" fill="#000" opacity=".2"/><circle cx="368" cy="406" r="11" fill="{N("#e8504a")}"/>'
        f'<path d="M357.5 403q10 -6 21 0M358 410q10 5 20 0M368 395q-6 11 0 22M368 395q7 11 0 22" stroke="{N("#fdf3e0")}" stroke-width="1.5" fill="none"/>'
            f'<path d="M361 400q2 -4 6 -4" stroke="#fff" stroke-width="1.8" opacity=".7" fill="none" stroke-linecap="round"/>')
    o.append(f'<g transform="translate(222 392)"><ellipse cx="2" cy="1" rx="20" ry="3" fill="#000" opacity=".2"/><path d="M-14 0V-20q0 -6 6 -6H8q6 0 6 6V0z" fill="{N("#2f7fc0")}"/><path d="M-10 0V-11h20V0z" fill="{N("#25669c")}"/>'
        f'<path d="M-14 -17q14 6 28 0" stroke="{N("#8cc4f0")}" stroke-width="1.6" fill="none"/><path d="M-5 -26q5 -6 10 0" stroke="{N("#1b4c74")}" stroke-width="2.2" fill="none"/><path d="M-3 -12h6v5h-6z" fill="{N("#f2b52e")}"/>'
            f'<path d="M14 -14h4v13h-4z" fill="{N("#25669c")}"/><path d="M15 -14l1 -8l2 0v8z" fill="{N("#f2b52e")}"/></g>')
    # fallen plane leaves
    lf = {N(c): [] for c in ("#d8a52e", "#c9752a", "#b8902e", "#e6c14a")}
    for _ in range(80):
        x, y = r.gauss(150, 170), r.uniform(378, 476)
        if not -360 < x < 720:
            continue
        s = .6 + (y - 370) / 130
        a = r.uniform(-.6, .6)
        r.choice(list(lf.values())).append(f"M{f(x)} {f(y)}l{f(2 * s)} {f((-3 + a) * s)}l{f(2 * s)} {f(1.4 * s)}l{f(3 * s)} {f((-1 + a) * s)}l{f(-1.4 * s)} {f(2.4 * s)}l{f(1.6 * s)} {f(1.6 * s)}l{f(-4 * s)} {f(.6 * s)}z")
    o += [f'<path d="{"".join(v)}" fill="{c}"/>' for c, v in lf.items() if v]
    return "".join(o)

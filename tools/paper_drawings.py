"""Draws content/research/<name>.svg, one small picture per paper on /research.

    python3 tools/paper_drawings.py

These are my own sketches of what each paper is about, not figures from the papers. Colours come from the
page: currentColor for lines, class "acc" for the orange accent, class "gel" for the light fill.
"""
from math import cos, exp, pi, radians, sin, sqrt
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "content" / "research"
W, H = 240, 160


def line(pts, extra=""):
    return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}" {extra}/>'


def poly(pts, extra=""):
    return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}z" {extra}/>'


def frange(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


def arrow(x0, y0, x1, y1, cls="", w=2.2):
    d = sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2)
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    s = 7
    head = f"M{x1 - s * ux - s * .6 * uy:.1f} {y1 - s * uy + s * .6 * ux:.1f}L{x1:.1f} {y1:.1f}L{x1 - s * ux + s * .6 * uy:.1f} {y1 - s * uy - s * .6 * ux:.1f}"
    return f'<path class="{cls}" d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}{head}" stroke-width="{w}"/>'


def ball(x, y, r=11):
    return f'<circle class="accfill" cx="{x}" cy="{y}" r="{r}"/>'


def torsion():
    cx, r, y0, y1, tw = 120, 36, 32, 132, 1.5
    pt = lambda a, t: (cx + r * sin(a + tw * t), y1 + (y0 - y1) * t + 9 * cos(a + tw * t))
    o = [f'<path class="gel" d="M{cx - r} {y0}V{y1}A{r} 9 0 0 0 {cx + r} {y1}V{y0}z" stroke="none"/>']
    for k in range(16):                                   # lines that were straight before twisting
        run = []
        for t in frange(0, 1, 40):
            if cos(k * pi / 8 + tw * t) >= -.02:
                run.append(pt(k * pi / 8, t))
            else:
                if len(run) > 1:
                    o.append(line(run))
                run = []
        if len(run) > 1:
            o.append(line(run))
    o += [f'<path d="M{cx - r} {y}A{r} 9 0 0 0 {cx + r} {y}" stroke-width="1.1"/>' for y in frange(y0, y1, 6)[1:-1]]
    o.append(f'<path d="M{cx - r} {y0}V{y1}A{r} 9 0 0 0 {cx + r} {y1}V{y0}" stroke-width="2"/><ellipse class="gel" cx="{cx}" cy="{y0}" rx="{r}" ry="9" stroke-width="2"/>')
    return "".join(o) + arrow(cx, 30, cx, 6, "acc") + '<path class="acc" d="M66 22a54 14 0 0 0 22 11M174 22a54 14 0 0 1-22 11m9 2-9-2 4-8" stroke-width="2.2"/>'


def network(cx, cy, r, step):
    o, n = [], int(r / step) + 2
    p = {}
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = (i + j * .5) * step, j * step * .866
            x, y = x + step * .16 * sin(i * 2.1 + j), y + step * .16 * cos(j * 1.7 + i)
            if x * x + y * y < (r - 3) ** 2:
                p[i, j] = (cx + x, cy + y)
    for (i, j), a in p.items():
        for d in ((1, 0), (0, 1), (-1, 1)):
            if (i + d[0], j + d[1]) in p:
                o.append(line([a, p[i + d[0], j + d[1]]], 'stroke-width="1.1"'))
    dots = "".join(f'<circle class="accfill" cx="{x:.1f}" cy="{y:.1f}" r="{max(1.5, step * .13):.1f}"/>' for x, y in p.values())
    return f'<circle class="gel" cx="{cx}" cy="{cy}" r="{r}" stroke-width="2"/>' + "".join(o) + dots


def review():
    return network(48, 80, 27, 10) + arrow(84, 80, 104, 80) + network(168, 80, 56, 21)


def transient():
    o = ['<path d="M34 16V136H222" stroke-width="1.6"/>']
    for top, tau, c in ((104, 26, ""), (72, 34, ""), (30, 44, "acc")):
        o.append(line([(34 + x, 136 - (136 - top) * (1 - exp(-x / tau))) for x in frange(0, 184, 60)], f'class="{c}" stroke-width="2.4"'))
    for x, s in ((62, 9), (118, 14), (186, 18)):          # the gel growing with time
        y = 136 - 106 * (1 - exp(-(x - 34) / 44))
        o.append(f'<rect class="gel" x="{x - s / 2}" y="{y - s / 2:.1f}" width="{s}" height="{s}" rx="2" stroke-width="1.8"/>')
    return "".join(o)


def visco():
    o = ['<path d="M34 16V136H222" stroke-width="1.6"/>']
    for k, c in ((.45, ""), (.7, ""), (1, "acc")):
        up = [(34 + 172 * k * t, 136 - 108 * k ** 1.5 * (.55 * t ** .6 + .45 * t ** 3)) for t in frange(0, 1, 30)]
        dn = [(34 + 172 * k * (.1 + .9 * t), 136 - 108 * k ** 1.5 * t ** 2.7) for t in frange(1, 0, 30)]
        o.append(line(up + dn, f'class="{c}" stroke-width="2.2" stroke-linejoin="round"'))
    return "".join(o)


def microvalve():
    cx, cy, a, k = 120, 80, 30, 62
    o = ['<path d="M8 18H232M8 142H232" stroke-width="3"/>']
    for c in (-54, -42, -30, -18, -7, 7, 18, 30, 42, 54):  # streamlines around a cylinder: y(1 - a^2/r^2) = c
        pts = []
        for x in frange(-112, 112, 70):
            lo, hi = abs(c), abs(c) + a + 4
            for _ in range(40):
                m = (lo + hi) / 2
                if m * (1 - a * a / (x * x + m * m)) < abs(c):
                    lo = m
                else:
                    hi = m
            y = lo * k / (k + max(0, lo - abs(c)) * .55)    # squeezed by the channel walls
            pts.append((cx + x, cy + (y if c > 0 else -y)))
        o.append(line(pts, 'stroke-width="1.3"'))
    return "".join(o) + f'<circle class="accfill" cx="{cx}" cy="{cy}" r="{a - 3}"/><circle class="gelsolid" cx="{cx}" cy="{cy}" r="14" stroke-width="2"/>'


def bent(cx, cy, r0, r1, a0, a1, layers, cells):
    """a bent strip with its grid; layers get darker towards the inside"""
    p = lambda r, a: (cx + r * cos(radians(a)), cy - r * sin(radians(a)))
    rs, o = frange(r0, r1, layers), []
    for i in range(layers):
        ring = [p(rs[i], a) for a in frange(a0, a1, 40)] + [p(rs[i + 1], a) for a in frange(a1, a0, 40)]
        o.append(poly(ring, f'fill="currentColor" fill-opacity="{.5 - .44 * i / max(1, layers - 1):.2f}" stroke-width="1.2"'))
    o += [line([p(r0, a), p(r1, a)], 'stroke-width="1.2"') for a in frange(a0, a1, cells)]
    return "".join(o) + line([p(r1, a) for a in frange(a0, a1, 40)], 'class="acc" stroke-width="3"')


def graded():
    return bent(120, 138, 62, 112, 22, 158, 5, 14)


def strip():
    flat = '<path class="gel" d="M16 24H224V38H16z" stroke-width="1.6"/><path class="acc" d="M16 24H224" stroke-width="3"/>' + "".join(f'<path d="M{x:.0f} 24V38" stroke-width="1.1"/>' for x in frange(16, 224, 13)[1:-1])
    return flat + bent(62, 118, 40, 54, 25, 155, 1, 9) + bent(172, 100, 24, 38, -205, 90, 1, 13)


def twist():
    n, half = 44, 17
    pt = lambda t, s: (18 + 204 * t + s * 5 * sin(3 * pi * t), 80 + s * half * 1.9 * cos(3 * pi * t) - 0 * t)
    o = []
    for i in range(n):
        a, b = i / n, (i + 1) / n
        front = cos(3 * pi * (a + b) / 2) >= 0
        o.append(poly([pt(a, -1), pt(b, -1), pt(b, 1), pt(a, 1)], f'class="{"gel" if front else "accfill"}" stroke-width="1.2"'))
    return "".join(o) + line([pt(t, -1) for t in frange(0, 1, 80)], 'stroke-width="2.2"') + line([pt(t, 1) for t in frange(0, 1, 80)], 'stroke-width="2.2"')


def shell():
    def pt(u, a):                                          # u along the axis, a around; dent under the ball
        d = 20 * exp(-((u - .5) / .16) ** 2) * exp(-((a - 78) / 26) ** 2)
        r = 44 - d
        return 30 + 164 * u + 12 * cos(radians(a)), 100 - r * sin(radians(a))
    outline = [pt(u, 90) for u in frange(0, 1, 40)] + [pt(1, a) for a in frange(90, -90, 20)] + [pt(0, a) for a in frange(-90, 90, 20)]
    o = [poly(outline, 'class="gel" stroke="none"')]
    o += [line([pt(u, a) for a in frange(-90, 90, 40)], 'stroke-width="1.1"') for u in frange(0, 1, 16)]
    o += [line([pt(u, a) for u in frange(0, 1, 60)], 'stroke-width="1.1"') for a in frange(-90, 90, 10)]
    o.append(f'<path d="M30 56A12 44 0 0 0 30 144" stroke-width="2"/>')
    return "".join(o) + ball(114, 62) + arrow(114, 10, 114, 44, "acc")


def sandwich():
    cx, cy = 120, 236
    p = lambda r, a: (cx + r * cos(radians(a)), cy - r * sin(radians(a)))
    a0, a1 = 53, 127
    band = lambda r0, r1, e: poly([p(r0, a) for a in frange(a0, a1, 30)] + [p(r1, a) for a in frange(a1, a0, 30)], e)
    core = [p(134 if i % 2 else 160, a) for i, a in enumerate(frange(a0, a1, 26))]
    return (band(134, 160, 'class="gel" stroke-width="1.2"') + line(core, 'stroke-width="1.3"')
            + band(160, 168, 'fill="currentColor" stroke-width="1.2"') + band(126, 134, 'fill="currentColor" stroke-width="1.2"')
            + ball(120, 56) + arrow(120, 6, 120, 38, "acc"))


DRAWINGS = {"torsion": torsion, "review": review, "transient": transient, "visco": visco, "microvalve": microvalve,
            "graded": graded, "strip": strip, "twist": twist, "shell": shell, "sandwich": sandwich}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in DRAWINGS.items():
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="none" stroke="currentColor" stroke-width="1.4" '
               f'stroke-linecap="round" stroke-linejoin="round">{draw()}</svg>\n')
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        print(name, len(svg))

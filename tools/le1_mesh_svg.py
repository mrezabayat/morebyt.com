"""Draws content/home/le1.svg, the home page figure, from two omsys runs of the NAFEMS LE1 case.

    python tools/le1_mesh_svg.py <coarse run folder> <fine run folder>

Needs numpy and vtk (omsys's own "vtk" environment has both). The case is in content/home/le1/:
the coarse run (mesh size 0.13 m) gives the triangles, the fine run (0.05 m) gives the curve.
Left: half of the membrane with the 10 MPa pull on its outer edge. Right: von Mises stress along A to B.
"""
import math
import sys
from pathlib import Path

import numpy as np
from vtkmodules.util.numpy_support import vtk_to_numpy
from vtkmodules.vtkIOHDF import vtkHDFReader

OUT = Path(__file__).resolve().parent.parent / "content" / "home" / "le1.svg"
STOPS = [(0, "DCE9FF"), (0.3, "9CC0FF"), (0.5, "4F7BFF"), (0.65, "2B2F8F"), (0.8, "FF6F61"), (1, "FFB199")]
K = 100                                   # SVG units per metre
OUTER, HOLE = (3.25, 2.75), (2.0, 1.0)    # half axes, m


def load(run):
    r = vtkHDFReader()
    r.SetFileName(str(Path(run) / "results" / "von_mises_stress.vtkhdf"))
    r.Update()
    g = r.GetOutput()
    if hasattr(g, "GetNumberOfPartitions"):
        g = g.GetPartition(0)
    pts = vtk_to_numpy(g.GetPoints().GetData())
    return g, pts, vtk_to_numpy(g.GetPointData().GetArray(0)).astype(float).reshape(len(pts), -1)[:, 0] / 1e6


def colour(t):
    for (a, c), (b, d) in zip(STOPS, STOPS[1:]):
        if t <= b:
            s = (t - a) / (b - a)
            return "#" + "".join(f"{round(int(c[i:i + 2], 16) * (1 - s) + int(d[i:i + 2], 16) * s):02x}" for i in (0, 2, 4))


def triangles(run):
    g, pts, v = load(run)
    groups = {}
    for c in range(g.GetNumberOfCells()):
        cell = g.GetCell(c)
        ids = [cell.GetPointId(k) for k in range(cell.GetNumberOfPoints())]
        t = round(min(1, v[ids].mean() / v.max()) * 24) / 24
        groups.setdefault(colour(t), []).append("M" + "L".join(f"{pts[k][0] * K:.0f} {-pts[k][1] * K:.0f}" for k in ids[:3]) + "z")
    return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in groups.items())


def arrows():
    out = []
    for i in range(12):
        t = math.radians(97 + i * (263 - 97) / 11)
        x, y = OUTER[0] * math.cos(t), OUTER[1] * math.sin(t)
        nx, ny = x / OUTER[0] ** 2, y / OUTER[1] ** 2
        n = math.hypot(nx, ny)
        nx, ny = nx / n, ny / n
        out.append(f'<path d="M{x * K + 5 * nx:.0f} {-(y * K + 5 * ny):.0f}L{x * K + 38 * nx:.0f} {-(y * K + 38 * ny):.0f}"/>')
    return "".join(out)


def main():
    _, pts, v = load(sys.argv[2])
    on = np.abs(pts[:, 1]) < 1e-6
    order = np.argsort(-pts[on][:, 0])                      # from the outer edge (A) to the hole (B)
    xs, vs = pts[on][order][:, 0], v[on][order]
    peak = vs.max()
    x0, x1, y0, top = 62, 318, 215, -205
    px = lambda x: x0 + (OUTER[0] - x) / (OUTER[0] - HOLE[0]) * (x1 - x0)
    py = lambda s: y0 - s / peak * (y0 - top)
    curve = "M" + "L".join(f"{px(a):.1f} {py(b):.1f}" for a, b in zip(xs, vs))
    stops = "".join(f'<stop offset="{o}" stop-color="#{c}"/>' for o, c in STOPS)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="mesh" viewBox="-374 -318 712 636" role="img" aria-label="Left: half of an elliptical steel membrane with an elliptical hole, divided into triangles, coloured by stress and pulled outwards by 10 MPa along its outer edge. Right: a graph of the stress from the outer edge, about {vs[0]:.0f} MPa, to the tip of the hole, {peak:.0f} MPa.">
<defs><g id="q" class="tri" stroke-width=".9" stroke-linejoin="round">{triangles(sys.argv[1])}</g>
<linearGradient id="st" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{top}">{stops}</linearGradient>
<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto"><path class="fill" d="M0 0 10 5 0 10z"/></marker></defs>
<use href="#q" transform="scale(-1 1)"/><use href="#q" transform="scale(-1 -1)"/>
<g class="ln" fill="none">
<g stroke-width="2.4" marker-end="url(#ar)">{arrows()}</g>
<path class="soft" d="M0 -304V304" stroke-width="1.4" stroke-dasharray="16 5 3 5"/>
<path d="M-325 0H-200" stroke-width="3"/>
<path class="soft" d="M{x0} {top - 10}V{y0}H{x1}" stroke-width="1.6"/>
</g>
<path class="area" d="{curve}V{y0}H{x0}z" fill="url(#st)"/>
<path class="ln curve" d="{curve}" pathLength="1" fill="none" stroke-width="3.5" stroke-linejoin="round"/>
<g class="fill"><circle cx="-325" cy="0" r="6"/><circle cx="-200" cy="0" r="6"/><circle cx="{x1}" cy="{top}" r="6"/>
<g font-size="24" font-weight="600"><text x="-340" y="8" text-anchor="end">A</text><text x="-186" y="8">B</text>
<text x="{x0}" y="{y0 + 30}">A</text><text x="{x1}" y="{y0 + 30}" text-anchor="end">B</text><text x="{x1 - 12}" y="{top - 16}" text-anchor="end">{peak:.0f} MPa</text></g></g>
<g class="note" font-size="22"><text x="-372" y="-262">10 MPa pull</text><text x="{x0}" y="-280">Stress from A to B</text>
<text x="{x0}" y="{y0 + 58}">outer edge</text><text x="{x1}" y="{y0 + 58}" text-anchor="end">hole tip</text></g>
</svg>
'''
    OUT.write_text(svg, encoding="utf-8")
    print(f"{OUT.name}: {len(svg)} bytes, A {vs[0]:.1f} MPa, peak {peak:.1f} MPa")


if __name__ == "__main__":
    main()

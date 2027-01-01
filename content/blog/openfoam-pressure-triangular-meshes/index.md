---
title: The OpenFOAM setting that controls pressure error on triangular meshes
seo_title: Cutting OpenFOAM pressure error on triangular meshes
description: One line in OpenFOAM's fvSchemes cut the pressure error on triangular meshes by 30 to 61 %. I tested it on two flows with exact solutions; here is how it works.
date: 2027-01-01
tags: OpenFOAM, CFD, verification
---

A flow simulation gives you two things: the velocity of the fluid and its pressure. On a triangular mesh, OpenFOAM can get the velocity nicely right while the pressure lags behind, and nothing warns you. The solver converges and the mesh check says OK.

The common advice is to change how gradients are computed. I tried that on two flows whose exact solution is known. It improved the velocity a lot and cut the pressure error by only about 11 to 14 %. Changing one other line in the settings, by itself, cut it by 30 to 61 %:

```cpp
interpolationSchemes { default skewCorrected linear; }
```

The rest of this post explains what that line does and how I tested it.

## Three OpenFOAM words

[OpenFOAM](https://www.openfoam.com) is a free, open-source package for simulating flows. You need three of its words here:

- **`simpleFoam`** is one of its solvers, the one for steady flow of a fluid whose density doesn't change. The name comes from SIMPLE, the algorithm it uses.
- **`fvSchemes`** is a small text file in every OpenFOAM case. It says how each term of the equations is approximated on the mesh. "fv" stands for finite volume.
- **`checkMesh`** is the tool that looks for bad cells in a mesh.

The finite volume method balances what flows in and out of each cell. OpenFOAM stores one velocity and one pressure at the centre of each cell, but the balance needs the values on the cell's faces. In 2D, a face is just an edge of the triangle. So the solver keeps asking one question: I know the values at two cell centres, what is the value on the face between them? The line above is one answer to that question.

## The problem

For steady, incompressible, laminar flow, the velocity **u** and the pressure *p* satisfy two equations:

```text
mass:       ∇·u = 0
momentum:   ρ (u·∇)u = −∇p + μ ∇²u
```

Here ρ is the density and μ the viscosity. The first says that no fluid appears or disappears. The second is Newton's second law: the left side is mass times acceleration, and the right side is the pressure and friction forces.

The pressure has no equation of its own. It is whatever makes the velocity satisfy the first equation. `simpleFoam` has to build a pressure equation from the flow through the faces, which is why the value on the face matters so much for it.

I solved two flows with known exact solutions, so the error can be computed directly:

![Two schematics. Left: Kovasznay flow in a 1 m square, with streamlines running from left to right and two small loops of backflow at the left side. Right: circular Couette flow between a turning inner cylinder and a fixed outer wall, with the 1 m square I solve lying between them. In both, the exact velocity is given on all four sides, and shading shows the exact pressure: it rises from left to right in Kovasznay flow and outwards in Couette flow](two-flows.svg)

The shading is the exact pressure. It changes by 2.2 Pa across the Kovasznay square and by 0.74 Pa across the Couette one.

- **Kovasznay flow** is an exact solution that looks like the flow behind a row of obstacles. Its Reynolds number, which compares inertia with friction, is 40.
- **Circular Couette flow** is the fluid between a turning cylinder and a fixed outer one. The fluid moves in circles, and the pressure grows outwards to hold it on its path. I solve only a square cut out of it.

The boundary conditions are the same for both:

- **Velocity:** the exact velocity on all four sides.
- **Pressure:** nothing physical is given. OpenFOAM still needs a condition, and I used its usual one: the pressure doesn't change in the direction normal to the side. That isn't quite true for these flows.

With no pressure given anywhere, the pressure is only known up to a constant, so I remove the average of its error before measuring it.

Then the question is simple. Refine the mesh, compare with the exact solution, and see how fast each error falls.

## What was already known

That the pressure can go wrong like this isn't new. "Order" below is how fast the error falls: at second order, halving the cell size divides it by four; at first order, by two; at zeroth order, it doesn't fall.

- [Cortellessa, Giacomini and Huerta (2025)](https://arxiv.org/abs/2501.00450) ran `simpleFoam` on triangular meshes of a ring-shaped Couette flow. The velocity was reasonable, but the pressure error stopped falling.
- [Syrakos and co-authors (2017)](https://arxiv.org/abs/1606.05556) showed that the `Gauss linear` gradient is zeroth order on general unstructured meshes, and that `leastSquares` restores second order for a Poisson problem.
- [Noriega and co-authors (2018)](https://ideas.repec.org/a/eee/matcom/v147y2018icp172-193.html) traced a drop from second to first order to the boundary conditions. I've only read the abstract.

I couldn't find in them which setting matters for the pressure in `simpleFoam`, so I changed the settings separately.

## The test

I ran OpenFOAM v2512 on triangular meshes made with Gmsh, from about 250 to 18,000 cells. A single series of meshes can be lucky or unlucky, so I used 12 families of meshes for Kovasznay flow and 4 for Couette flow.

Each family starts from a slightly different cell size and is refined three times, halving the cell size each time. The settings compared are below. `gradSchemes` says how gradients are computed, `interpolationSchemes` how values are carried to the faces, and `div(phi,U)` does the same for the term (u·∇)u:

| Name | `gradSchemes` | `interpolationSchemes` and `div(phi,U)` |
| --- | --- | --- |
| plain | `Gauss linear` | `linear` |
| better gradient scheme | `pointCellsLeastSquares` | `linear` |
| better interpolation | `Gauss linear` | `skewCorrected linear` |
| both | `pointCellsLeastSquares` | `skewCorrected linear` |

Errors are measured at the cell centres and combined over the area (an L2 norm). The pressure errors look small, about 0.3 % of the pressure range with plain settings at 15,000 cells. The trouble is how slowly they fall.

## Gradient for velocity, interpolation for pressure

The chart shows the pressure error, which is how far the computed pressure is from the exact one. Lower is better, and a steeper line means it falls faster as the mesh is refined.

!drawing[Median pressure error against number of cells for Kovasznay and Couette flow. In both, the errors with the plain settings and with the better gradient scheme fall slowly and stay close together, while those with better interpolation and with both fall faster](pressure-error-vs-cells.svg)

The lines pair up by interpolation, not by gradient, and the gap grows as the mesh gets finer. At about 15,000 cells, the median error relative to the plain settings is:

| Settings | Pressure, Kovasznay | Pressure, Couette | Velocity, Kovasznay | Velocity, Couette |
| --- | --- | --- | --- | --- |
| better gradient scheme | 0.89 | 0.86 | 0.57 | 0.66 |
| better interpolation | 0.43 | 0.39 | 1.26 | 0.99 |
| both | 0.30 | 0.23 | 0.37 | 0.44 |

So each setting mostly fixes a different variable: least squares helps the velocity, and the interpolation helps the pressure. On its own, the interpolation made the velocity worse in 10 of the 12 Kovasznay families, so you want both.

Even then the pressure isn't second order. From about 250 to 15,000 cells, its median order goes from 0.78 to 1.20 on Kovasznay flow and from 0.72 to 1.32 on Couette flow. The pressure condition on the boundary may be one reason; I didn't measure its share.

Here is the pressure error on one Kovasznay mesh of 14,788 cells, before and after the interpolation change:

![Maps of the pressure error on the same mesh with plain settings and with better interpolation. The error is concentrated in a thin band along the left, right and top sides. An enlarged corner shows that the triangles there are irregular, while those further in are equilateral with almost no error. The band is clearly weaker with the better interpolation](pressure-error-map.png)

The worst cell with plain settings is off by 0.078 Pa, about 3.5 % of the whole pressure change. Most of the error sits near the boundary, where Gmsh's triangles are irregular. They cover 9 % of the area but hold 86 % of the squared pressure error (I counted a triangle as irregular if its longest side is more than 5 % longer than its shortest). In the middle the triangles are nearly equilateral and the error stays small, though the change makes it slightly larger in places.

## Down to one line

"Interpolation" above means two lines, so I split them. I used two meshes for each flow, A and B, with about 14,000 to 16,000 cells. They differ slightly in cell size, which is enough for Gmsh to arrange the triangles differently. The numbers are the pressure error relative to plain: 1.00 means no change, and 0.45 means the error fell to 45 %.

| `skewCorrected linear` used in | Kovasznay, mesh A | Kovasznay, mesh B | Couette, mesh A | Couette, mesh B |
| --- | --- | --- | --- | --- |
| `div(phi,U)` only | 1.00 | 1.01 | 1.00 | 1.00 |
| `interpolationSchemes` only | 0.45 | 0.70 | 0.39 | 0.51 |
| both lines | 0.44 | 0.69 | 0.39 | 0.51 |

The convection scheme does nothing for the pressure here. The whole gain comes from `interpolationSchemes`. How big it is depends on the mesh, but all four agree on which line matters.

That fits what the line does: in `simpleFoam`, it sets the flow through each face that the pressure equation has to balance.

The likely mechanism is geometric:

!drawing[Two neighbouring triangles. The line between their cell centres crosses the shared face slightly away from the middle of the face, so linear interpolation gives the value at the wrong point](skewness.svg)

`linear` interpolates along the line between two cell centres. In a mesh of irregular triangles, that line misses the centre of the face. This offset is called skewness, and `skewCorrected` uses the gradient to correct for it.

Refinement doesn't remove it. In one family, the maximum skewness reported by `checkMesh` over four levels was 0.20, 0.30, 0.22 and 0.26. Every mesh passed the check.

## Is it the mesh or the boundary?

The map leaves a doubt. The irregular triangles are also the ones near the boundary, and more than 0.1 m away from it none of the settings changed the pressure error by more than 22 %. Perhaps the line only repairs something at the boundary.

So I made the middle irregular too: I took one mesh family for each flow, moved every interior node in a random direction by up to 20 % of the cell size, and ran it again. These are the pressure errors more than 0.1 m away from the boundary:

| Kovasznay flow | about 1,000 cells | about 4,000 | about 15,000 |
| --- | --- | --- | --- |
| plain | 0.029 | 0.026 | 0.026 |
| better gradient scheme | 0.030 | 0.028 | 0.029 |
| `interpolationSchemes` only | 0.014 | 0.0076 | 0.0060 |
| better gradient scheme and `interpolationSchemes` | 0.015 | 0.0066 | 0.0034 |

Couette flow does the same: from the coarsest to the finest mesh, the error goes from 0.0044 to 0.0037 with plain settings, and from 0.0018 to 0.0004 with both changes.

It's the mesh. When the triangles are irregular everywhere, the pressure error with plain settings almost stops falling, much as Cortellessa and co-authors reported, and least squares alone doesn't help. With the interpolation line it falls again, and with both changes at about first order. On an ordinary mesh this is easy to miss, because Gmsh fills the middle of a simple square with nearly perfect triangles.

## Two things that surprised me

**One mesh study can tell you almost anything.** This is the pressure order you would report from the last refinement alone, for each of the 12 Kovasznay families:

!drawing[Pressure order from the last refinement for 12 mesh families. Plain settings and the better gradient scheme range from about -0.1 to 1.5; better interpolation ranges from 0.6 to 1.2 and both from 0.5 to 1.5](last-order-scatter.svg)

With plain settings it runs from −0.07 to 1.52, so one family says the pressure has stopped converging and another says it converges at order 1.5. They differ only in a starting cell size between 0.091 and 0.109 m.

**A better pressure didn't give a better pressure force.** I added up the pressure along the whole boundary and compared the net force with the exact one. With both changes, its error was about 20 % *larger* than with plain settings, on both flows, though always below 1.3 % of the force. The least-squares gradient causes that; the interpolation change alone moved it by about 2 %. If force is what you need, check force, not the pressure field.

Using `Gauss skewCorrected linear` as the gradient instead avoids most of the penalty, with a similar pressure error and a somewhat larger velocity error.

## What I would use

For steady laminar flow on triangles, I'd start with:

```cpp
gradSchemes          { default pointCellsLeastSquares; }
interpolationSchemes { default skewCorrected linear; }
```

I tested exactly this pair, with `div(phi,U)` left at `Gauss linear`, on the same four meshes. The pressure error was 0.24 to 0.64 of plain and the velocity error 0.42 to 0.64. On the shaken meshes of about 15,000 cells, the pressure error was 0.18 of plain for both flows.

Then check it on your own case, on more than one family of meshes, and look at the quantity you'll actually report.

## What this doesn't show

- Only triangles in 2D, laminar flow, and the velocity given on the whole boundary. I didn't test quadrilaterals, 3D, turbulence or a flow with an outlet.
- I used central convection schemes, not upwind ones.
- Iteration error isn't the cause: on the four meshes, a residual tolerance of 1e-9 instead of 1e-6 changed the pressure error by less than 0.2 %, and some velocity errors by up to about 15 %. The mesh families ran at 1e-6, the other tests at 1e-9.
- The shaken meshes are one family per flow and one random pattern.

## Data

I generated the cases with [omsys](https://github.com/omsys-project/omsys), the open-source tool I'm building, and changed the scheme lines in a modified copy, because omsys has no option for them. Its own OpenFOAM settings are the ones called "both" above.

- [mesh-study.csv](mesh-study.csv): every run of the mesh families, including a few at about 60,000 cells
- [scheme-lines.csv](scheme-lines.csv): the runs that split the lines
- [shaken-meshes.csv](shaken-meshes.csv): the runs on the irregular meshes, with errors over the whole square
- [kovasznay.case.yaml](kovasznay.case.yaml) and [couette.case.yaml](couette.case.yaml): the two cases for omsys

If you know of earlier work that separates these settings for the pressure, please tell me and I'll add it here.

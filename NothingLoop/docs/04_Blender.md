# Working with the Blender project

Open [CMF-Loop-Editions.blend](../Project/CMF-Loop-Editions.blend). The file was checked in Blender 4.3.2. The cameras, lighting, font and display textures are included. No external script is required to open the project. Use the scene selector in the top bar.

| Scene | Purpose | Reference or data |
|---|---|---|
| 01 | Three rear finishes | [Loop-Editions.avif](../Reference/Loop-Editions.avif) |
| 02, 03, 04 | Chalk, Signal and Ink front/rear pairs | [Loop-Chalk.avif](../Reference/Loop-Chalk.avif), [Loop-Signal.avif](../Reference/Loop-Signal.avif), [Loop-Ink.avif](../Reference/Loop-Ink.avif) |
| 05 | All displays | [Loop-Screens.avif](../Reference/Loop-Screens.avif) |
| 06 | Ink camera close-up | [Loop-Optics.avif](../Reference/Loop-Optics.avif) |
| 07 | Signal grip extended at frame 41 | [Loop-Weave.avif](../Reference/Loop-Weave.avif) |
| 08 | Chalk ports and lower edge | [Loop-Frame.avif](../Reference/Loop-Frame.avif) |
| 09, 10, 11 | Editable Chalk, Signal and Ink | Shared geometry, different materials |
| 12 | Envelope and 16 volume allocations | [fit.csv](../Data/fit.csv) |

![Lower edge](../Reference/Loop-Frame.avif)

In this edition, Blender saves renders under `Project/output/` in a subdirectory named for the scene number. The project embeds three WebP display textures. Their AVIF copies in the reference gallery are for viewing.

## Editing safely

1. Work in a separate revision. Scenes 01–08 use collection instances. Open scenes 09–11 to work on parts. Press Home to frame the assembly and Numpad 7 for the rear or Ctrl + Numpad 7 for the front.
2. Use groups A through E for enclosure, display, camera assembly, service details and Loop. Mesh edits propagate across linked variants. Make the relevant data single-user first if the geometry should change for just one finish.
3. Change a finish via its object material slots. Check the active material and existing links before changing shared materials. The strap uses a procedural weave. Keep the selvedge, stitching, cap and rubber base consistent.
4. Scrub frames 1 to 41. Inspect the shape key named `Under tension` on `Loop | spring web`. Confirm both edges, transverse stitches and side seams move with the web. The anchor points should stay fixed.
5. To change artwork, replace the image on the relevant Arc material. Preserve its UV mapping and pack the replacement. Check the artwork against the front cut-out.
6. Render presentation scenes with Cycles using F12. The gallery uses a separate edge-aware noise reduction step with normal and albedo passes. A fresh render may differ in grain, framing resolution and edge filtering.

## Fit checks

The local origin is at body centre. Positive X points to the right in a rear view, positive Y toward the top and positive Z toward the back. One scene unit represents 1 mm. Studio instances have additional transforms. Take measurements on the editable assembly or in scene 12.

Use [fit.csv](../Data/fit.csv) for the actual allocations. For each axis compute the absolute centre distance minus half the sum of the two sizes. If all three results are negative the axis-aligned boxes intersect. All 120 pairs pass the nominal non-overlap check. Front and second rear cameras have a Y gap of 2.15 mm. The upper keeper starts 0.30 mm above the cell envelope along Z.

The exterior model uses overlapping display surfaces and decorative geometry. It is unsuitable as a watertight manufacturing solid. No complete PCB, flex routing, tolerance stack, thermal simulation, antenna layout, waterproofing or supplier assembly is included.

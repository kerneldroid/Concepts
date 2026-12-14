# CMF Phone Loop

**Independent industrial design concept · Revision 2 · 14 December 2026**

A short woven band on the back gives your fingers a second point of contact while your thumb reaches across the screen. The band lifts from the side and rests close to the shell when released. The round cap at its base is a proposed service fastener. It stays closed during use.

[![Chalk, Signal and Ink rear views, from left to right](Reference/cover.jpg)](Reference/Loop-Editions.avif)

[Open the Blender project](Project/CMF-Loop-Editions.blend) · [Explore the grip](docs/02_Loop.md) · [Read the specifications](docs/03_Specifications.md)

## Finishes

The three finishes share the same body and camera layout. Each square render shows the back, the display and a close view of the lenses. Open a finish below for the full 2048 × 2048 AVIF.

| Render | Body and grip | Studio view | Wallpaper |
| --- | --- | --- | --- |
| [Chalk](renders/Chalk.avif) | Warm white shell and orange webbing | [Front and back](Reference/Loop-Chalk.avif) | [Arc Chalk](Reference/Arc-Chalk.avif) |
| [Signal](renders/Signal.avif) | Orange shell and graphite webbing | [Front and back](Reference/Loop-Signal.avif) | [Arc Signal](Reference/Arc-Signal.avif) |
| [Ink](renders/Ink.avif) | Midnight blue shell, slate webbing and orange stitching | [Front and back](Reference/Loop-Ink.avif) | [Arc Ink](Reference/Arc-Ink.avif) |

The [EVT1 render](renders/EVT1.avif) imagines a factory display check. The serial number and “PASS” labels are graphic elements. No physical prototype was tested for this study.

## Inspect the model

Open the [editable file](Project/CMF-Loop-Editions.blend) in Blender 4.3.2. Select scene **07 · Weave** and scrub from frame **1** to **41** to see the band lift. Scenes **09–11** contain the individual finishes. Scene **12** shows the proposed component layout.

The nominal body measures **155.6 × 72 × 8.4 mm** before protrusions. The model illustrates the exterior and reserves space for 16 internal parts. The grip, battery capacity, camera stabilisation and price remain proposals. This independent concept has no official launch or manufacturing approval.

## Film

[Build the 18-second film](video/README.md) from the Blender model using the [C++ renderer](video/loop.cpp). The source includes camera motion, animated titles, light effects, the [V2 stereo mix](video/assets/loop-v2.m4a) and the sound arrangement.

## Documentation

| Guide | Contents |
| --- | --- |
| [Project overview](docs/00_START_HERE.md) | Revision history, retained design choices and file map |
| [Industrial design](docs/01_Design.md) | Form, finishes, colour values and artwork |
| [Loop mechanism](docs/02_Loop.md) | Attachment points, movement, service concept and prototype checks |
| [Specifications](docs/03_Specifications.md) | Dimensions, optical allowances, hardware targets and UK cost scenario |
| [Blender workflow](docs/04_Blender.md) | Scene map, editing, rendering and clearance checks |
| [Sources and open questions](docs/05_Evidence.md) | Component references and evidence still required |
| [Archive notes](docs/history/README.md) | Original notes, earlier views and differences from the source archive |

The [specification data](Data/spec.json) links to the model and wallpapers. The [fit table](Data/fit.csv) gives the centre coordinates and dimensions of each reserved volume in millimetres.

## File integrity

Run `sha256sum -c SHA256SUMS.txt` from the repository root to check the packaged files. The [DM Mono licence](docs/DM-Mono-OFL.txt) covers the font embedded in the Blender file.

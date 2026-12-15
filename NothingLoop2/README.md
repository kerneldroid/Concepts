# Nothing Loop 2

**CMF Phone Loop · R3.1 and P01 · 15 December 2026**

A woven band lifts from the back of the phone to form a finger grip. When the band settles back into its channel, the frame around it can swing out to support the phone on a desk. This independent design study follows [Revision 2](../NothingLoop/).

## Four views

Each image opens at 3072 × 3072. Each Blender file contains its own display artwork, materials, animation and DM Mono typeface.

| Sienna | Iolite |
| --- | --- |
| [![Sienna with the band at rest](renders/Sienna.avif)](renders/Sienna.avif) | [![Iolite with the finger grip raised](renders/Iolite.avif)](renders/Iolite.avif) |
| Terracotta shell and amber tab · [Sienna model](Models/Loop-Sienna.blend) | Plum shell and mint stitching · [Iolite model](Models/Loop-Iolite.blend) |
| **Sulfur** | **P01 · Sample 017** |
| [![Sulfur with the stand extended](renders/Sulfur.avif)](renders/Sulfur.avif) | [![P01 with the blue band over a cylindrical gauge](renders/P01.avif)](renders/P01.avif) |
| Light olive shell and yellow tab · [Sulfur model](Models/Loop-Sulfur.blend) | White shell and blue grip · [P01 model](Models/Loop-P01.blend) |

The [material palette](palette.csv) gives sRGB and OKLCH values for the shell, perimeter, alloy, webbing, thread and heel of each R3.1 finish. P01 is a digital fit study.

## Inspect the mechanism

Open a model directly in **Blender 4.3.2**. The files use lossless Zstandard compression. Select **05 / Assembly** to edit individual parts. The camera scenes use instances of this assembly, so edits carry through to the other views. Use **01 / Pair** for the front and back, **02 / Optics** for the lenses and **06 / Stand** for the desk position. Press F12 in a camera scene to render with Cycles.

| Assembly frame | What to inspect |
| --- | --- |
| 1 | The band lies in the channel with the frame folded. |
| 41 | The band forms a grip while the frame stays against the shell. |
| 65 | The band returns to the channel before the frame moves. |
| 101 | The frame rotates 54° around its transverse hinge. |

The body measures **155.6 × 72 × 8.4 mm** before protrusions. The two attachment centres are 66 mm apart. In the stand scene the phone edge and the heel touch the same plane, with the phone tilted 34.24° from vertical.

### What P01 checks

In **03 / Gauge**, frame 41 places a 16.50 mm diameter cylinder under the raised band. The cylinder clears the band and frame in this pose. The measured section of webbing grows from 50.42 to 62.74 mm, about 24.4%. In **04 / Latch**, witness marks help reveal any rotation of the fastener.

These are geometric checks. A physical sample is still needed to measure tension, wear, friction and stability under load. The rear hardware, display and optics are design proposals.

## Build the film

The [video sources](video/) produce an 18-second film at 1920 × 1080 and 30 fps. The film uses the three R3.1 finishes. [The shot list](video/sequence.py) drives the camera and mechanism. [The sound bank](video/bank.py) aligns the effects with the edit. The grip reaches its raised position at 7.5 seconds, settles at 9.5 seconds and the stand reaches its stop at 10.5 seconds.

Use Linux, Blender 4.3.2 with an NVIDIA OptiX device, Python 3.14, Git and FFmpeg with libx264 and AAC. Run the following from this directory with Blender on your PATH.

```sh
cd video
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install "earshot @ git+https://github.com/Leonxlnx/earshot.git@7a7f7c5c70d4a763a1eca4b3666af7c77e313f97"
python fonts.py
python bank.py
python build_soundtrack.py
blender -b --python-exit-code 1 -P build_promo_video.py -- 0 540
python assemble_promo.py
```

The renderer writes frames 0000–0539 to `video/frames/` and skips completed frames. Move the affected frames aside before changing their lighting or animation. The compositor adds titles and gradients and writes `video/Nothing-Loop-2.mp4`. To revise the mix alone, run `python build_soundtrack.py` and replace the audio without rendering new frames.

```sh
ffmpeg -i Nothing-Loop-2.mp4 -i master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 339k -ar 48000 -movflags +faststart Nothing-Loop-2-Remix.mp4
```

The film uses the original title fonts from [Nothing](https://nothing.tech/). The [font helper](video/fonts.py) converts the web fonts locally. If the asset URLs change, place NType 82 Regular, NType 82 Headline, Ndot 55, Ndot 57 and Lettera Mono LL in `video/fonts/` as `type.otf`, `headline.otf`, `dot.otf`, `bold.otf` and `mono.otf` respectively. The models include [DM Mono under the SIL Open Font License](Models/DM-Mono-OFL.txt).

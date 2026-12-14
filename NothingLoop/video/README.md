# CMF Phone Loop film

The 18-second edit has 1,080 frames at 1920 × 1080 and 60 fps. The CPU renderer reads the three finishes from the [Revision 2 Blender file](../Project/CMF-Loop-Editions.blend). It uses Embree for ray intersections and custom material shading. The edit includes the revised V2 stereo mix and final title timing.

## Build

Use Linux x86-64 with GNU Make 4.3 or newer, GCC with C++17 and OpenMP, Embree 4 development headers and libraries, Blender 4.3.2, Python 3.12 and FFmpeg with libx264 and AAC. The tested Embree version is 4.3.3. On Debian 13 the development package is `libembree-dev`.

From the repository root, run the following commands in a terminal.

```sh
cd video
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
make preview
make movie
```

The preview writes 13 PNGs to `build/preview/`. The full edit writes `build/CMF-Phone-Loop-V2.mp4`. A single RGB frame buffer is reused throughout the render. Run one render at a time in each working directory.

To render only the strap sequence, starting at six seconds, run this command from the same directory.

```sh
make movie START=360 FRAMES=150 OUTPUT=build/strap.mp4
```

## Source map

| File | Role |
| --- | --- |
| [export.py](export.py) | Read scenes 09–11, capture frames 1 and 41, export triangles, corner normals and finish materials. |
| [arc.py](arc.py) | Recreate the three original screen textures at 1620 × 3600 from the model's Arc generator. |
| [loop.cpp](loop.cpp) | Trace the device meshes, interpolate the grip, shade the surfaces and sample motion over the shutter interval. |
| [shots.py](shots.py) | Set the camera, lighting, finish, placement and grip tension for each shot. |
| [film.py](film.py) | Sample the camera paths, run the renderer and feed frames and stereo audio to FFmpeg. |
| [post.cpp](post.cpp) and [post.py](post.py) | Apply highlight diffusion, glints, vignetting and dithering. |
| [titles.py](titles.py) | Animate the colour names and end title. |
| [remake.py](audio/remake.py) and [master.py](audio/master.py) | Arrange the V2 score, effects and stereo master. |

Frame numbers start at zero. The original camera curves use 30 time units per second. The film driver samples them twice per unit. Material routing depends on the original object order in the edit scenes. If you reorder or add parts, compare the generated `build/materials.txt` with the IDs used in the renderer.

## Titles and sound

The [title masks](assets/titles/) reproduce the original lettering without installing fonts. For new wording, put matching font files in `video/fonts/` under the names `Ndot-55.otf`, `NType82-Headline.otf` and `LetteraMonoLL-Regular.otf`. The font files are excluded from this repository.

The full render uses [the V2 stereo track](assets/loop-v2.m4a) directly. Only rebuilding the score requires network access. Run the following from `video/` to download the instrument recordings, verify their hashes, regenerate the 48 kHz master and use it for the film.

```sh
make music
make movie AUDIO=build/audio/master.wav OUTPUT=build/remix.mp4
```

[fetch.py](audio/fetch.py) checks each file against [samples.json](audio/samples.json). The recordings come from [VS Chamber Orchestra Community Edition](https://github.com/sgossner/VSCO-2-CE), recorded by Sam Gossner and Simon Dalzell, with sample editing by Elan Hickler. The [CC0 dedication](audio/CC0.txt) applies to those source recordings.

import argparse
import subprocess as sp
import sys
from pathlib import Path
from PIL import Image
from post import process
from shots import scene


def frame_request(n):
    t = n / 2
    ns = 4
    if (
        79 < t < 114
        or 150 <= t < 180
        or 256 < t < 278
        or 390 <= t < 412
        or 451 < t < 485
    ):
        ns = 6
    if 82 < t < 95 or 451 < t < 480:
        ns = 8
    u = t + 0.25
    shutter = 0.205 if (u < 90 or 150 <= u < 300 or 390 <= u < 509) else 0.245
    lines = [f"build/frame.rgb 1920 1080 {ns}"]
    for k in range(ns * 4):
        f = u + ((k + 0.5) / (ns * 4) - 0.5) * shutter
        lines.append(" ".join(map(str, scene(f))))
    return ("\n".join(lines) + "\n").encode()


def frames(indices):
    with sp.Popen(["./build/render"], stdin=sp.PIPE, stdout=sp.PIPE) as render:
        try:
            for n in indices:
                render.stdin.write(frame_request(n))
                render.stdin.flush()
                if render.stdout.readline().strip() != b"build/frame.rgb":
                    raise RuntimeError(f"Renderer stopped at frame {n}")
                if n % 30 == 0:
                    print("Frame", n, file=sys.stderr)
                yield n, process(n)
        finally:
            render.stdin.close()
        if render.wait() != 0:
            raise RuntimeError("Rendering failed")


def encode(start, count, audio, output):
    if not audio.is_file():
        raise FileNotFoundError(audio)
    output.parent.mkdir(exist_ok=True, parents=True)
    tmp = output.with_suffix(".partial.mp4")
    options = (
        ["-c:a", "copy"]
        if start == 0 and count == 1080 and audio.suffix == ".m4a"
        else ["-c:a", "aac", "-b:a", "288k", "-ar", "48000"]
    )
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-framerate",
        "60",
        "-s:v",
        "1920x1080",
        "-i",
        "pipe:0",
        "-ss",
        str(start / 60),
        "-t",
        str(count / 60),
        "-i",
        str(audio),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-filter_threads",
        "2",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_range",
        "tv",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-threads",
        "4",
        "-crf",
        "14",
        "-profile:v",
        "high",
        "-level:v",
        "4.2",
        "-maxrate",
        "42M",
        "-bufsize",
        "56M",
        "-g",
        "120",
        *options,
        "-movflags",
        "+faststart",
        "-metadata",
        "title=CMF Phone Loop",
        str(tmp),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for _, rgb in frames(range(start, start + count)):
            encoder.stdin.write(rgb)
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise RuntimeError("FFmpeg failed")
    tmp.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--frames", type=int, default=1080)
    parser.add_argument(
        "--output", type=Path, default=Path("build/CMF-Phone-Loop-V2.mp4")
    )
    parser.add_argument("--audio", type=Path, default=Path("assets/loop-v2.m4a"))
    args = parser.parse_args()
    if args.preview:
        dest = Path("build/preview")
        dest.mkdir(exist_ok=True)
        for i, data in frames(
            [45, 94, 142, 256, 323, 410, 559, 622, 690, 754, 833, 922, 1048]
        ):
            Image.frombytes("RGB", (1920, 1080), bytes(data)).save(
                dest / f"{i:04d}.png"
            )
    else:
        if not 0 <= args.start < args.start + args.frames <= 1080:
            parser.error("Select frames within 0 to 1079")
        encode(args.start, args.frames, args.audio, args.output)

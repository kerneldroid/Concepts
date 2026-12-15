import os
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from sequence import cuts

events = dict(
    zip(
        cuts[:-1],
        [
            "toggle/shutter_open",
            "camera/shutter",
            "tick/metal",
            "boom/deep",
            "toggle/rocker_on",
            "toggle/key_down",
            "toggle/rocker_off",
            "switch/small",
            "toggle/micro",
            "toggle/key_up",
            "lock/latch",
            "tick/glass",
            "toggle/latch",
            "whoosh/heavy",
            "toggle/shutter_shut",
            "switch/electronic",
            "switch/panel",
            "glitch/hit",
            "boom/short",
        ],
    )
)
events.update(
    {
        195: "switch/power_strip",
        225: "dial/click",
        274: "toggle/off",
        285: "swipe/hand",
        315: "lock/latch",
        495: "tick/metal",
    }
)
extra = [
    "whoosh/airy",
    "whoosh/stick",
    "whoosh/plank",
    "swipe/hand",
    "rise/reverse",
    "riser/snatch",
    "glitch/chirp",
    "impact/metal",
    "boom/wide",
    "hat/closed",
    "hat/pedal",
    "snare/tight",
    "clap/electro",
    "kick/punch",
    "kick/electro",
    "rim/click",
    "tick/wood",
    "glitch/data",
]


def render(pair):
    k, s = pair
    p = Path("sfx") / (str(k) + ".wav")
    if not p.exists():
        sp.run(
            [
                os.environ.get("EARSHOT", "earshot"),
                "make",
                "--sound",
                s,
                "--seed",
                str(1982 + sum(map(ord, str({195: 189, 285: 290}.get(k, k))))),
                "-o",
                str(p),
            ],
            check=True,
        )


if __name__ == "__main__":
    Path("sfx").mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        list(
            ex.map(
                render, list(events.items()) + [(e.replace("/", "_"), e) for e in extra]
            )
        )

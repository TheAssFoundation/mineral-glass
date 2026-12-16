#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Refresh the showcase atlases from a checkout with its Qt widget module installed.

Run python -B demo/export-cursors.py on a Plasma Wayland machine. Each shader
sample gets a new Qt process with a private kwinrc. No Apply or live theme edits.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image

HERE = Path(__file__).resolve().parent
CURSOR = HERE.parent / "cursor"
sys.path.insert(0, str(CURSOR))
from bake import View, render, sprite
from shapes import shapes

MATERIALS = {"liquid": 1, "black-opal": 3, "sapphire": 6, "patina": 5,
             "amethyst": 18, "amber": 7, "emerald": 17, "ruby": 12}


def sample(key):
    if key == "sapphire":
        return None  # The packaged, untextured fallback.
    with tempfile.TemporaryDirectory() as directory:
        profile = json.dumps({"version": 1, "OpticalShader": key}, separators=(",", ":"))
        Path(directory, "kwinrc").write_text(f"[Effect-liquidglass]\nUnifiedMaterial={profile}\n")
        # Isolate Qt's graphics backend from the baker's surfaceless EGL.
        result = subprocess.run([sys.executable, "-B", "-c",
            "from material import texture; from pathlib import Path; import sys; "
            "w,h,pixels=texture(); Path(sys.argv[1]).write_bytes(pixels); print(w,h)",
            str(Path(directory, "pixels"))], cwd=CURSOR, check=True, stdout=subprocess.PIPE,
            env={**os.environ, "XDG_CONFIG_HOME": directory}, text=True)
        if f"Mineral Glass model {MATERIALS[key]}," not in result.stdout:
            raise RuntimeError(result.stdout)
        w, h = map(int, result.stdout.splitlines()[-1].split())
        return w, h, Path(directory, "pixels").read_bytes()


def atlas(texture):
    view = View(0, texture)
    sheet = Image.new("RGBA", (9 * 156, 9 * 156))
    slots = {}
    index = 0
    try:
        for name, frames in shapes():
            if name.startswith("kite-"):  # Pre-0.4.1 poses
                continue
            size = 128 if name.startswith("rock-") or name == "left_ptr" else 96
            start = index
            for frame in frames:
                side, x, y, data = sprite(render(view, frame), frame, size)
                picture = Image.frombytes("RGBa", (side, side), data, "raw", "BGRa").convert("RGBA")
                sheet.paste(picture, (index % 9 * 156, index // 9 * 156))
                index += 1
            slots[name] = dict(start=start, frames=len(frames), delay=frame.delay,
                               size=size, side=side, x=x, y=y)
    finally:
        view.close()
    assert index == 81 and len(slots) == 59
    return sheet, dict(columns=9, stride=156, roles=slots)


if __name__ == "__main__":
    output = HERE / "cursors"
    output.mkdir(exist_ok=True)
    # View configures software GL; sample the Vulkan textures first.
    samples = {key: sample(key) for key in MATERIALS}
    for key, texture in samples.items():
        sheet, layout = atlas(texture)
        sheet.save(output / f"{key}.webp", lossless=True, method=5)
    (output / "layout.json").write_text(json.dumps(layout, indent=2) + "\n")

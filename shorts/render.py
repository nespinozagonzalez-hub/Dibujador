"""render — turn a short's JSON spec into a 1080x1920 MP4.

    python3 shorts/render.py shorts/specs/demo_collins.json            # full video
    python3 shorts/render.py shorts/specs/demo_collins.json --still 4.5 # one frame as PNG

Spec (times in seconds):
{
  "out": "demo.mp4",
  "audio": "voz.wav",                      # optional: your voice-over, mixed in as is
  "shots": [ {"image": "...", "duration": 9, "focus": [0.5, 0.4], "draw": 3.0, ...} ],
  "captions": [ {"t0": 0.5, "t1": 3.0, "text": "..."} ]
}
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neon  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "EBGaramond-Italic.ttf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--still", type=float, help="render only the frame at this time, as PNG")
    ap.add_argument("--out")
    a = ap.parse_args()

    spec = json.load(open(a.spec))
    base = os.path.dirname(os.path.abspath(a.spec))
    W, H, fps = neon.W, neon.H, spec.get("fps", neon.FPS)
    shots = [neon.Shot(s, base) for s in spec["shots"]]
    starts = np.cumsum([0] + [s.dur for s in shots])
    total = float(starts[-1])
    caps = spec.get("captions", [])
    cap = neon.Captioner(FONT, size=spec.get("caption_size", 66))
    cap_y = spec.get("caption_y", 1590)
    embers = neon.Embers(n=spec.get("embers", 80), box=(0, 120, W, H - 120))
    vig = neon.vignette()
    rng = np.random.default_rng(7)

    def frame(t, dt):
        i = int(np.searchsorted(starts, t, side="right") - 1)
        i = min(i, len(shots) - 1)
        E = shots[i].energy(t - starts[i])
        embers.step(t, dt)
        embers.splat(E, t, gain=0.9)
        flick = 1.0 + 0.035 * np.sin(t * 7.3) * np.sin(t * 3.1 + 1.0)
        E = neon.bloom(E * flick) * vig
        rgb = neon.tonemap(E).astype(np.float32)
        for c in caps:
            if c["t0"] <= t <= c["t1"]:
                k = min(1.0, (t - c["t0"]) / 0.18, (c["t1"] - t) / 0.18)
                col, al = cap.layer(c["text"])
                y = cap_y - col.shape[0] // 2
                al = al[..., None] * k
                rgb[y:y + col.shape[0]] = rgb[y:y + col.shape[0]] * (1 - al) + col * al
        rgb += rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)  # film grain
        return np.clip(rgb, 0, 255).astype(np.uint8)

    if a.still is not None:
        # run embers forward so they are spread out, then grab the frame
        for k in range(int(a.still * fps)):
            embers.step(k / fps, 1 / fps)
        out = a.out or os.path.splitext(spec.get("out", "still.mp4"))[0] + f"_{a.still:.1f}s.png"
        out = os.path.join(base, out) if not os.path.isabs(out) else out
        Image.fromarray(frame(a.still, 1 / fps)).save(out)
        print(out)
        return

    out = os.path.join(base, a.out or spec["out"])
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if spec.get("audio"):
        cmd += ["-i", os.path.join(base, spec["audio"]), "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(total * fps))
    for k in range(n):
        p.stdin.write(frame(k / fps, 1 / fps).tobytes())
        if k % fps == 0:
            print(f"\r{k / fps:5.1f}/{total:.1f}s", end="", flush=True)
    p.stdin.close()
    p.wait()
    print(f"\n{out}")


if __name__ == "__main__":
    main()

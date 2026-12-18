"""render — turn a short's spec into a 1080x1920 MP4.

    python3 shorts/render.py shorts/specs/demo_collins.json            # full video
    python3 shorts/render.py shorts/specs/demo_collins.json --still 4.5 # one frame as PNG

A spec is a dict (JSON, or built in Python — see reels/):
{
  "out": "demo.mp4",
  "clean": "demo_sin_subtitulos.mp4",      # optional: same video without captions
  "audio": "voz.wav",                      # optional: your voice-over, mixed in as is
  "shots": [ {"image": "...", "duration": 9, ...} | {"art": (L, T), "duration": 6, ...} ],
  "captions": [ {"t0": 0.5, "t1": 3.0, "text": "...", "y": 1480, "size": 66} ]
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
import tinta  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "EBGaramond-Italic.ttf")


def _ffmpeg(out, fps, audio=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{neon.W}x{neon.H}", "-r", str(fps), "-i", "-"]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", out]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def render(spec, base=".", still=None, still_out=None):
    W, H, fps = neon.W, neon.H, spec.get("fps", neon.FPS)
    shots = [neon.Shot(s, base) for s in spec["shots"]]
    starts = np.cumsum([0] + [s.dur for s in shots])
    total = float(starts[-1])
    # optional time warp to fit a recorded voice: [(source_t, output_t), ...] knots, captions in output time
    warp = spec.get("timewarp")
    if warp:
        w_src, w_out = np.array(warp, np.float64).T
        src = lambda t: float(np.interp(t, w_out, w_src))  # noqa: E731
        total = float(w_out[-1])
    else:
        src = lambda t: t  # noqa: E731
    caps = spec.get("captions", [])
    capers = {}
    cap_y = spec.get("caption_y", 1590)
    cap_w = spec.get("caption_width", W - 200)
    look = spec.get("style", "neon")
    embers = neon.Embers(n=spec.get("embers", 80), box=(0, 120, W, H - 120))
    vig = neon.vignette()
    paper = tinta.paper(spec.get("paper_seed", 0)) if look == "tinta" else None
    rng = np.random.default_rng(7)

    def captioner(size):
        if size not in capers:
            capers[size] = neon.Captioner(FONT, size=size, width=cap_w, look=look,
                                          weight=spec.get("caption_weight", 600))
        return capers[size]

    def frame(t, dt):
        ts = min(src(t), float(starts[-1]) - 1e-3)
        i = int(np.searchsorted(starts, ts, side="right") - 1)
        i = min(i, len(shots) - 1)
        Eb, Er, fl = shots[i].energy(ts - starts[i])
        if look == "tinta":
            rgb = tinta.composite(Eb, Er, fl, paper, rng)
        else:
            E = Eb + Er + fl
            embers.step(t, dt)
            embers.splat(E, t, gain=spec.get("ember_gain", 0.9))
            flick = 1.0 + 0.035 * np.sin(t * 7.3) * np.sin(t * 3.1 + 1.0)
            E = neon.bloom(E * flick) * vig
            rgb = neon.tonemap(E).astype(np.float32)
        clean = rgb.copy() if spec.get("clean") else None
        for c in caps:
            if c["t0"] <= t <= c["t1"]:
                k = min(1.0, (t - c["t0"]) / 0.15, (c["t1"] - t) / 0.15)
                col, al = captioner(c.get("size", spec.get("caption_size", 66))).layer(c["text"])
                y = c.get("y", cap_y) - col.shape[0] // 2
                al = al[..., None] * k
                rgb[y:y + col.shape[0]] = rgb[y:y + col.shape[0]] * (1 - al) + col * al
                if clean is not None and c.get("keep_in_clean"):
                    clean[y:y + col.shape[0]] = clean[y:y + col.shape[0]] * (1 - al) + col * al
        grain = rng.normal(0, 2.2, (H, W, 1)).astype(np.float32) if look != "tinta" else 0
        out = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        return out, (np.clip(clean + grain, 0, 255).astype(np.uint8) if clean is not None else None)

    if still is not None:
        # one or several frames (times ascending) -> PNG(s); several are laid out as a contact sheet
        times = still if isinstance(still, (list, tuple)) else [still]
        ims, k = [], 0
        for ts in times:
            while k < int(ts * fps):
                embers.step(k / fps, 1 / fps); k += 1
            ims.append(Image.fromarray(frame(ts, 1 / fps)[0]))
        if len(ims) == 1:
            ims[0].save(still_out)
        else:
            sheet = Image.new("RGB", (W // 3 * len(ims), H // 3))
            for i, im in enumerate(ims):
                sheet.paste(im.resize((W // 3, H // 3)), (i * W // 3, 0))
            sheet.save(still_out)
        return still_out

    audio = os.path.join(base, spec["audio"]) if spec.get("audio") else None
    pipes = [_ffmpeg(os.path.join(base, spec["out"]), fps, audio)]
    if spec.get("clean"):
        pipes.append(_ffmpeg(os.path.join(base, spec["clean"]), fps, audio))
    n = int(round(total * fps))
    for k in range(n):
        a, b = frame(k / fps, 1 / fps)
        pipes[0].stdin.write(a.tobytes())
        if b is not None:
            pipes[1].stdin.write(b.tobytes())
        if k % fps == 0:
            print(f"\r{k / fps:5.1f}/{total:.1f}s", end="", flush=True)
    for p in pipes:
        p.stdin.close()
        p.wait()
    print()
    return os.path.join(base, spec["out"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--still", type=float, help="render only the frame at this time, as PNG")
    ap.add_argument("--out")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    base = os.path.dirname(os.path.abspath(a.spec))
    if a.out:
        spec["out"] = a.out
    if a.still is not None:
        out = a.out or os.path.splitext(spec["out"])[0] + f"_{a.still:.1f}s.png"
        print(render(spec, base, still=a.still, still_out=os.path.join(base, out)))
    else:
        print(render(spec, base))


if __name__ == "__main__":
    main()
